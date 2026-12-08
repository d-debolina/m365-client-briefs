# REMIND – flow design (Power Automate, standard connectors only)

Two cloud flows in one solution, owned by a licensed service user (for example `automation@contoso.example`)
that has **Send As** on the shared mailbox `reminders@contoso.example`.

## Data (SharePoint site "Client Services")

| Item | Type | Key columns |
|---|---|---|
| `ClientRegister.xlsx` → table `Clients` | Excel table in a document library | ClientID, ClientName, Country, ReturnType, Frequency, DueDay, ToEmail, CcEmails (semicolons), Active |
| `Reminder Templates` | SharePoint list | TemplateKey (`Country|ReturnType`), Subject, BodyHtml (multi-line, plain text), Active |
| `Reminder Runs` | SharePoint list | Period, Status (Draft / Approved / Sending / Done), Emails, Approver, TestTo |
| `Send Log` | SharePoint list | **RunKey** (single line, *indexed*, **Enforce unique values = Yes**), ClientID, Status (Queued / Sent / Failed / Bounced), Attempt, Error |

`RunKey` = `ClientID-ReturnType-yyyy-MM`, for example `CL-0002-VAT-2027-02`. Enforcing unique values is what makes a
duplicate impossible, even if the flow runs twice.

## Flow 1 – "REMIND – monthly run" (Recurrence, 1st of the month, 06:00 local)

1. **Recurrence** – monthly, day 1. Set the time zone explicitly.
2. **Compose `Period`** – `formatDateTime(utcNow(),'yyyy-MM')`
3. **List rows present in a table** (Excel Online (Business)) – table `Clients`, Filter Query `Active eq 'Yes'`,
   Settings → Pagination **On**, threshold 5000 (default page is 256 rows).
4. **Get items** (SharePoint) – `Reminder Templates` where `Active eq 1`; **Get items** – `Send Log` where
   `substringof('-<Period>', RunKey)` (or a `Period` column) to know what's already sent.
5. **Filter array** – clients that are due this period (Monthly always; Quarterly when month is 1, 4, 7, 10) and whose
   RunKey is not in the log. One action for the whole list instead of a Condition per client.
6. **Create item** in `Reminder Runs` (Status = Draft, Emails = `length(body('Filter_array'))`).
7. **Send an email from a shared mailbox (V2)** – 3 sample reminders rendered with the real data, sent to the team only.
8. **Start and wait for an approval** (Approvals) – "Approve and send N reminders for <Period>?" with the counts per
   template and the link to the run item. Reject → Status = Cancelled, stop.
9. **Apply to each** over the filtered clients – Concurrency **On, degree 5** (Exchange still sends 30/min; the rest
   queue, so keep it low):
   - **Scope "Try"**
     - **Create item** in `Send Log` (RunKey, Status = Queued). *If this fails because the RunKey exists, another run
       already claimed it → the Catch scope marks it skipped and nothing is sent.*
     - **Send an email from a shared mailbox (V2)** – From `reminders@…`, To `ToEmail`, CC `CcEmails` (semicolon list
       works as-is), Subject/Body = template with `replace()` for each `{{placeholder}}`, Importance Normal.
       In test mode, To = `TestTo` and CC empty.
     - **Update item** – Status = Sent, SentAt = `utcNow()`.
   - **Scope "Catch"** (Configure run after: *has failed*) – **Update item** Status = Failed, Error =
     `result('Try')` first error message. (If the Create item failed on the unique key, write nothing.)
10. **Update item** `Reminder Runs` → Done, plus **Post message in a chat or channel** (Teams) with Sent / Failed counts.

Template fill expression (BodyHtml), one `replace()` per placeholder:

```
replace(replace(replace(replace(replace(replace(
  first(body('Filter_template'))?['BodyHtml'],
  '{{ClientName}}', items('Apply_to_each')?['ClientName']),
  '{{ReturnType}}', items('Apply_to_each')?['ReturnType']),
  '{{Period}}', variables('AboutPeriod')),
  '{{DueDate}}', variables('DueDate')),
  '{{DocsBy}}', variables('DocsBy')),
  '{{RunKey}}', variables('RunKey'))
```

**Action budget per email ≈ 5** (Create item, Try scope, Send, Update item, Catch scope evaluation). For 1,000 clients
that's about 5,000 actions plus ~40 for the run. A Microsoft 365 licence gives the flow owner **6,000 actions per 24 h**
once the transition period ends (phased rollout from April 2027). Keep it lean, or split by country over two days, or
license the flow (Process licence) if the client list grows.

## Flow 2 – "REMIND – bounce watcher"

1. **When a new email arrives in a shared mailbox (V2)** – mailbox `reminders@…`, Folder Inbox.
2. **Condition** – Subject starts with `Undeliverable` or From contains `postmaster` / `MAILER-DAEMON`.
3. **Compose** – find the RunKey in the subject: the original subject ends with `[CL-0002-VAT-2027-02]`, and NDRs
   quote it, so take the text between the last `[` and `]`.
4. **Get items** `Send Log` where RunKey = that value → **Update item** Status = Bounced.
5. **Post** in the Client Services Teams channel: "Reminder to <client> bounced – please check the address."

Delivery itself: the connector returns success when Exchange **accepts** the message, not when it's delivered. Bounces
(Flow 2) and **message trace** in the Exchange admin center are how you prove delivery or failure.
