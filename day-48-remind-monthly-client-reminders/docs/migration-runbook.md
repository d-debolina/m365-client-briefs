# REMIND – mailbox move runbook (5 people, 1 team address)

Fictional tenant: `contoso.example`. Source: personal Outlook.com accounts for each person, and the team address
`office@contoso.example` hosted on Google (Gmail with the company domain).

## 1. Tenant and licences
- Microsoft 365 Business Standard for the 5 people (they want desktop Outlook). Business Basic is enough for web/mobile only.
- Add and verify the domain, but **don't switch MX yet**.
- Create mailboxes: `asha@`, `ravi@`, … and a **shared mailbox** `office@` (no licence up to 50 GB) plus `reminders@`
  for the automation. Give the team Full Access + Send As.

## 2. Move the mail
| Source | Method | What moves | Notes |
|---|---|---|---|
| Google mailbox `office@` (Google Workspace) | EAC → Migration → **Google Workspace migration** batch | Mail, calendar, contacts | Needs a Google Cloud project + service account; exclude the `[Gmail]` folder to avoid duplicates. |
| Gmail without Workspace admin | EAC → **IMAP migration** with an app password | Mail only | Exclude `[Gmail]`. |
| Each person's Outlook.com account | EAC → **IMAP migration** (Outlook.com needs two-step verification + an **app password**) | Mail only | Contacts and calendar: export from Outlook to PST/CSV and import, or have each person do it. |
| Anything left | Outlook desktop → Import/Export → PST | Mail, calendar, contacts | Last resort; slow but complete. |

Run a **pilot with one mailbox** first and compare item counts per folder before you do the rest.

## 3. Cut over (one evening)
1. Final incremental sync of every batch.
2. Change **MX** to Microsoft 365. Keep the old mail running for at least two weeks.
3. Add **SPF** (`v=spf1 include:spf.protection.outlook.com -all`; merge with any other senders, one SPF record only),
   turn on **DKIM** for the domain, then publish **DMARC** starting at `p=none` with reports.
4. Complete the batches. Set up Outlook on every PC and phone.

## 4. Before the first reminder run
- DKIM and DMARC in place for at least a week (1,000 client emails from a brand-new domain setup is exactly what spam
  filters look at).
- Send 20 test reminders to your own external test addresses (Gmail, Outlook.com, a company address) and check spam folders.
- Check the outbound spam policy in Defender: default limits are fine for ~2,000 recipients a day, but don't lower them.

## 5. Hand over
- Global admin moved to the client (two named admins, MFA, break-glass account), your access removed or reduced.
- Documentation: this runbook, the flow design, where the register lives, how to add a template, how to re-run safely.
- 30-minute training: editing the register, approving the run, reading the Send Log.
