# Day 71 · RELAY – Retrieve, Exclude, Limit, Audit, Yield

A forwarding flow on a shared mailbox was off for weeks and thousands of emails were never forwarded.
RELAY is a **copy** of that flow, run by hand, that forwards the missed messages **once each**, only from
**inside the outage window**, **newest day first**, at a pace Exchange Online is happy with. The live flow is never touched.

> Everything here is fictional: mailbox, senders, subjects, message IDs and times.

## What's inside
| Path | What it is |
|---|---|
| `data/shared-mailbox-inbox.csv` | 149 messages around a short outage (stand-in for the real 8,200), incl. one duplicate and a few already tagged |
| `data/live-flow-log.csv` | What the live flow forwarded before and after the outage |
| `data/backfill-window.csv` | Window start/end in UTC, forward-to and test addresses |
| `flow/flow-design.md` | The instant flow step by step, plus why each choice |
| `docs/runbook.md` | Run sheet: before, test, bulk, after |
| `scripts/relay.py` | Teaching model of the rules: `plan`, `simulate` (with an interruption and resume), `reconcile` |
| `out/` | Generated plan, send log and reconciliation |
| `tests/test_relay.py` | 5 tests |
| `architecture.*` | Diagram (PNG / SVG / editable DOT); `scripts/diagram.py` redraws it |

## How to use
1. `python scripts/relay.py all` → 87 messages to forward over 4 days; run 1 stops after 25, run 2 resumes; reconciliation is clean.
2. `python -m pytest tests` → 5 passed.
3. In a trial tenant: create a shared mailbox, a `RELAY-Sent` category, and build the flow from `flow/flow-design.md`.

Checked on Microsoft Learn on 24 Dec 2026: *Get emails (V3)* returns up to 1,000 emails and its From/Subject filters
only scan the first 250 (use Search Query); mailbox `$search` returns up to 1,000 results; Office 365 Outlook connector
allows 300 calls per connection per 60 s; Exchange Online allows 30 messages a minute and 10,000 recipients per rolling
24 h per sender, and sends through delegated access count against the delegate. The script is a model of the rules, not Power Automate.
