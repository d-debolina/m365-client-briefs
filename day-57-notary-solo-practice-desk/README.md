# Day 57 · NOTARY – Notice, One list, Talk, Alert, Review, Yet-to-invoice

**One desk for a solo professional practice** on Microsoft 365: requests arrive through several mailboxes, three
marketplaces, a website form and missed-call emails, and each one becomes a task in a single **Desk** list, matched by
editable **intake rules** (no AI on emails), with a duplicate guard. After a phone call, the lawyer dictates a note into a
one-screen **Dictate** app on the iPhone and sets the type and due date with one tap each. A **daily digest** lists
deadlines, overdue items, everything waiting on a client for more than three days, and work that is done but not invoiced.
Protected corporate-client accounts are never connected. Built for a fictional practice, `contoso-law.example`.

> Everything here is fictional: the practice, clients, emails and phone numbers. Build and test with fictional data only.

## What's inside
| Path | What it is |
|---|---|
| `data/intake_rules.csv` | 12 intake rules (priority, channel, field, match → type, due days, create/ignore) |
| `data/inbox.json` | 14 test emails: 3 marketplaces, website form, missed call, voicemail, client replies, an offer accepted, a newsletter, a forwarded protected-client email, an unknown sender and 2 duplicates |
| `data/known_clients.csv` | 5 fictional clients (reference + email) |
| `data/desk.csv` | 12 existing Desk items (open, waiting, done, invoiced or not) |
| `data/dictation_tests.csv` | 10 dictated notes with the expected type, due date and client |
| `app/dictate-app.md` | The Dictate canvas app: controls and Power Fx (SharePoint connector only) |
| `prompts/dictation-to-task.md` | Optional AI path: prompt, JSON schema, validation (premium + credits) |
| `docs/build-notes.md` | Lists, views, the flows, phone options, confidentiality guard-rails, test plan |
| `docs/running-costs.md` | Running-cost template (US list prices, Dec 2026) |
| `scripts/notary.py` | Offline twin: `triage`, `dictate`, `digest`, `all` |
| `out/` | `triage-log.md`, `new_items.csv`, `dictation-results.csv`, `digest-2027-03-08.md` |
| `tests/test_notary.py` | 5 tests |
| `architecture.*` | Diagram (PNG / SVG / editable DOT); `scripts/diagram.py` redraws it |

## How to use
1. `python scripts/notary.py triage` → 14 messages: 10 tasks created, 2 duplicates skipped, 2 ignored (newsletter, protected client)
2. `python scripts/notary.py dictate` → 10/10 notes parsed as expected
3. `python scripts/notary.py digest --today 2027-03-08` → 4 overdue, 4 due today, 4 waiting, 2 to invoice
4. `python -m pytest tests` → 5 passed
5. In a trial tenant: create the lists from `docs/build-notes.md`, build the intake and reminders flows, then the Dictate app.

`notary.py` uses only the standard library. Its dictation parser is a rule-based stand-in (English test phrases) so you
can check the expected results without premium licences or credits. Checked on Microsoft Learn on 15 Dec 2026: the
Power Automate mobile app reached end of support on 31 Aug 2026 (so no button flows or home-screen widget; use a
Power App in Power Apps mobile), AI Builder / prompt actions make a flow premium and consume AI Builder credits or
Copilot Credits, shared mailboxes need no licence up to 50 GB, and Teams call records need an organisation-wide
application permission. The flows and app are untested samples.
