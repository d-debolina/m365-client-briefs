# Day 48 · REMIND – Register, Email, Merge, Inspect, Never-twice, Document

A kit for a small professional-services firm moving to **Microsoft 365** that wants its monthly
**return-filing reminders to ~1,000 clients** sent by **Power Automate** instead of by hand:
a personalised email per client with its own To and CC list, templates per country and return type,
a human approval before the bulk send, **no duplicates even if the flow runs twice**, and a send log with bounces.
Built for a fictional firm on the `contoso.example` domain.

> Everything here is fictional: clients, addresses (reserved `example.*` domains), people and due dates.

## What's inside
| Path | What it is |
|---|---|
| `data/clients.csv` | 1,001 client rows (with 5 deliberate problems for the validator) |
| `data/templates.csv` | 7 active templates (`Country|ReturnType`) + an inactive DEFAULT |
| `data/send_log.csv` | Earlier send log, including 3 reminders already sent in the demo period |
| `scripts/remind.py` | `validate` the register; `plan --period YYYY-MM [--test-to addr]` builds the run offline and checks it against the sending and flow-action limits |
| `scripts/make_sample_data.py` · `scripts/diagram.py` | Recreate the data and the diagram |
| `flow/flow-design.md` | Both flows action by action: monthly run (preview → approval → claim key → send → log) and bounce watcher |
| `docs/migration-runbook.md` | Outlook.com + Google-hosted mail to Exchange Online, DNS (SPF/DKIM/DMARC), cut-over and handover |
| `docs/preview-2027-02.md` · `out/batch-2027-02.json` | What the approver sees, and the batch the flow would send |
| `tests/test_remind.py` | 6 tests (validator, skip already-sent, safe re-run, quarterly months, test mode, limits) |
| `architecture.*` | Diagram (PNG / SVG / editable DOT) |

## How to use
1. `python scripts/make_sample_data.py`
2. `python scripts/remind.py validate` → 5 issues (bad addresses, comma CCs, missing template, duplicate). Exit code 1 until fixed.
3. `python scripts/remind.py plan --period 2027-02` → 762 emails, 1,850 recipients, at least 26 minutes at 30 messages/minute, ~3,850 flow actions.
4. `python scripts/remind.py plan --period 2027-02 --test-to you@yourtenant` → same run, everything to one test inbox.
5. `python -m pytest tests` → 6 passed
6. In a trial tenant: create the lists from `flow/flow-design.md` (set **Enforce unique values** on `RunKey`), upload the register as an Excel table, then build the two flows.

Limits and features were checked on Microsoft Learn on 8 Dec 2026; re-check before you publish or quote.
