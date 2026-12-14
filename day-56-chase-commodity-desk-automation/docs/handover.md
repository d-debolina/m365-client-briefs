# CHASE handover (template)

| Item | Value |
|---|---|
| Solution name / version | CHASE 1.0.0.x |
| Environments | Dev / Test / Prod (managed) |
| Service account owning connections | svc-chase@contoso-commodities.example |
| Business owner | Head of Operations |
| Technical owner | (client IT contact) |

## What runs, and when
| Component | Trigger | What it does | What to check when it fails |
|---|---|---|---|
| Log documents (agent flow) | New email in trade-ops@ | Saves PDFs, reads them, logs documents | Run history; CHASE log list; connection status |
| Daily chase (agent flow) | 07:00 every working day | Saves chase DRAFTS, posts a summary | Drafts folder; Document rules list |
| Draft confirmation (agent flow) | Called by the agent | Fills the Word template | Template file name and content control tags |
| CHASE agent | Chat in Teams | Answers "what's outstanding" | Knowledge sources still pointing at the lists |

## Common changes (no code)
- New document type: add a row to **Document rules**, add the type to the prompt's list, add a test email.
- New counterparty: add the trade with its counterparty email; vessel matching only works for that sender.
- Change chase timing: edit `due_days` in **Document rules**.

## Never automated (by design)
- Bank detail and payment instruction changes, price or quantity changes, sending any email.

## Tests
- Send the fictional emails in `data/mailbox.json` to the test mailbox and compare the CHASE log with `out/events.json`.
