# TARMAC flow build (cloud flow, standard connectors only)

Everything below uses standard connectors (Office 365 Outlook, SharePoint, Excel Online (Business),
Content Conversion), which Microsoft 365 licences cover. Only the optional desktop-flow step needs
Power Automate Premium. Untested sample: build it in a trial tenant first.

## 0. Prepare
- Shared mailbox `air-ops@` (no licence needed for a shared mailbox). The flow owner needs Full Access
  + Send As only if you add reply emails.
- SharePoint site **Air Ops** with libraries:
  - `Booking PDFs` (archive, folder per month)
  - `ERP Upload Queue` (one workbook per day: `ERP-Upload-YYYY-MM-DD.xlsx`, table `tblErpJobs`,
    25 columns from `data/erp_columns.csv`, all columns formatted as **Text** so Excel doesn't turn
    `03-MAR-27` into a date or drop leading zeros in `020-...`)
- SharePoint list **TARMAC Log**: Title (MAWB, indexed, enforce unique values), Status (Queued /
  Exception / Duplicate), Reason, Platform, MessageId, Received, PdfLink.
- SharePoint list **IATA Lookup** (from `data/iata_to_locode.csv`) and **Senders** (from `data/senders.csv`).

## 1. Trigger
`When a new email arrives in a shared mailbox (V2)` → Folder Inbox, **Include Attachments = Yes**,
**Only with Attachments = Yes** (both default to No, and Create file then fails with 400).
Settings → **Concurrency control on, degree 1**: Excel doesn't support simultaneous writes to one file.
Trigger condition (Settings) so only the known senders start a run:
`@or(endsWith(triggerOutputs()?['body/from'], '@aerobook.example'), endsWith(triggerOutputs()?['body/from'], '@freightgrid.example'))`

## 2. Archive (always first, so nothing is lost even if parsing fails)
Apply to each attachment where `endsWith(toLower(items('Apply_to_each')?['name']), '.pdf')`
→ SharePoint `Create file`, folder `/Booking PDFs/@{formatDateTime(utcNow(),'yyyy-MM')}`,
name `@{formatDateTime(utcNow(),'yyyyMMdd-HHmmss')}-@{items('Apply_to_each')?['name']}`.

## 3. Read
`Html to text` (Content Conversion) on the body → `Initialize variable Body`.
Get the layout for the sender from the **Senders** list. One `Switch` on layout: `colon` / `pipe`.
In each branch, Compose actions with the expressions in `docs/expressions.md`.

## 4. Map and check
- Origin/Destination: `Get items` on IATA Lookup, filter `Title eq '<code>'`; if empty → exception.
- Dates: rebuild ISO, then `formatDateTime(<iso>, 'dd-MMM-yy')` and `toUpper()`.
- MAWB check digit: `equals(mod(int(substring(replace(<mawb>,'-',''),3,7)),7), int(substring(replace(<mawb>,'-',''),10,1)))`
- Numbers: `replace(<value>, ',', '')`.
- Duplicate: `Get items` on TARMAC Log filter `Title eq '<mawb>'` (Excel filter queries don't accept
  column names with `_`, and the ERP header names are fixed, so the log list is the duplicate check).

## 5. Append
If everything passes: Excel `Add a row into a table` → today's workbook, `tblErpJobs`, DateTime Format
**ISO 8601**; then create the TARMAC Log item (Queued). Otherwise create the Log item (Exception + reason)
and post a Teams message to the ops channel with the PDF link.

## 6. Export the CSV
Scheduled flow at 17:00: `List rows present in a table` (pagination on) → `Create CSV table`
(Columns: Automatic keeps the header order) → SharePoint `Create file` `ERP-Upload-YYYY-MM-DD.csv`.
The operator uploads that CSV in the ERP. Optional: an attended desktop flow does the upload clicks
(needs Power Automate Premium for the person whose connection runs it).

## Limits to remember (Microsoft Learn, checked 13 Dec 2026)
- Excel Online (Business): 25 MB file, 100 calls / 60 s per connection, 5 MB per request,
  writes can take up to 30 s to show, file can stay locked up to 6 minutes after the connector used it.
- Content Conversion "Html to text": 5 MB max content; links become `text[link]`; lines wrap at 80 chars
  (keep labels short and test long commodity descriptions).
- .msg/.eml/.ics attachments are not returned by the Outlook trigger.
