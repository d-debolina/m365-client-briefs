# Day 82 · LOBBY – Log, Obtain approval, Book a reference, Brief the team, Yield a handover

A hotel's first Power Automate pilot on standard Microsoft 365 licences: supplier PDFs that arrive in a shared
mailbox become rows in a **Purchase Requests** list, go to the right department approver (plus the general manager
above a threshold), get a reference number on approval and are filed in the right folder. Two smaller follow-ons post
a morning **events briefing** and a **restaurant tables** summary to Teams.

> All data is fictional (Contoso / Fabrikam-style names, `.example` domains, 555 phone numbers). The reservation
> snapshot is an illustrative shape, not any vendor's real API format.

## What's inside
| Path | What it is |
|---|---|
| `docs/concept.md` | The short written concept: process steps, data fields, interfaces, licences, open questions |
| `flow/flow-design.md` | LOBBY-1 to LOBBY-4 step by step: trigger settings, duplicate guard, approvals, reference expression, error handling |
| `docs/handover-template.md` | One-page handover sheet per flow (purpose, owner, trigger, connectors, error handling) |
| `data/incoming-emails.csv` | 31 fictional emails: PDFs, a photo, no attachment, an unknown sender and one duplicate delivery |
| `data/suppliers.csv`, `data/approvers.csv` | Supplier → department, department → approver and second-approval threshold |
| `data/events.csv`, `data/reservations-snapshot.json` | Inputs for the Teams briefing and tables post |
| `scripts/lobby.py` | Rules model → `out/intake.csv`, `out/briefing.md`, `out/tables-post.md` |
| `tests/test_lobby.py` | 6 tests |
| `scripts/make_data.py`, `scripts/diagram.py` | Regenerate the data and the diagram |
| `architecture.*` | Diagram (PNG / SVG / editable DOT) |

## How to use
1. `python scripts/lobby.py` → what the flow should do with every sample email (18 to approval, 12 to review, 1 skipped duplicate).
2. `python -m pytest tests` → 6 passed.
3. Build the lists from `docs/concept.md` and the flows from `flow/flow-design.md`, then send the sample PDFs to a test mailbox and compare with `out/intake.csv`.

Checked on Microsoft Learn on 30 Dec 2026: the shared-mailbox trigger needs *Include Attachments = Yes* or attachment
content is null; `.msg`/`.eml`/`.ics` attachments aren't returned by the trigger; approval emails carry attachments up
to 5 MB; Office 365 Connectors (incoming webhooks) in Teams were retired in 2026, so posts use the Teams connector or Workflows.
