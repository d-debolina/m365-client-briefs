# TRIAGE · flow design (solution-aware)

Everything lives in one solution **TRIAGE** with environment variables and connection references, so it moves Dev → Test → Prod with pipelines.

## Environment variables
`triage_SharedMailbox` · `triage_ReportTypesJson` (contents of `data/report_types.json`) · `triage_ServiceDeskHost` · `triage_ExceptionsChannel`.
Report types are data, not code: a new report type is a new JSON entry, not a new flow.

## Flow 1 · Report intake (automated)
1. Trigger: **Office 365 Outlook → When a new email arrives in a shared mailbox (V2)**, folder `Reports`, include attachments, *only with attachments* off (some reports are inline).
2. Classify with the rules from `triage_ReportTypesJson` (Filter array on sender, subject keywords, attachment extension). No match → exception.
3. Compose the idempotency key: `concat(triggerOutputs()?['body/internetMessageId'], '|', <type>)`. The internet message id stays the same if the email is re-processed (don't use `guid()`, it's random). The repo's Python hashes it only to keep keys short.
4. **List rows** in Dataverse table `triage_processed` filtered on the key → if a row exists, stop (duplicate).
5. Extract: PDF → **Run a prompt** (docs/extraction-prompt.md); XLSX/CSV → save to a SharePoint staging folder → **Excel Online (Business) → Run script** (Office Script returns JSON).
6. **Parse JSON**, then a Condition per required field. Any error → exception.
7. Decide (fixed rule per type, see `scripts/triage.py`) → **Fabrikam Service Desk → CreateTicket** (custom connector) with the Idempotency-Key header, or **AddNote**.
8. Write `triage_processed` (key, type, customer, action, ticket id, run url).
9. Move the email to `Reports/Done`.

## Exceptions (never silent)
Configure a **Scope: Try / Catch**. Catch runs after *has failed* or *has timed out* and:
- writes `triage_exception` (key, reason, raw JSON, link to the email and the flow run),
- posts an adaptive card to the MSP's Teams channel with **Retry**, **Create ticket manually** and **Ignore** buttons,
- moves the email to `Reports/Needs review`.

## Retries
On the CreateTicket action: retry policy **Exponential**, count 4, minimum interval PT10S. 409 counts as success (the ticket already exists). 400/422 → exception (bad mapping, retrying won't help). 401/403 → exception + alert the owner, because the connection is broken.

## Logging
`triage_processed` + `triage_exception` in Dataverse feed a Power BI page: reports per type per day, exceptions by reason, mean time from email to ticket.
