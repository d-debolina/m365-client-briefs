# Day 56 · CHASE – Capture, Harvest, Assemble, Schedule, Evidence

A **trade-document chaser for a commodity trading desk**, built in a 40-hour sprint on Copilot Studio agent flows,
SharePoint lists and Outlook: every counterparty email is logged against the right trade, each PDF is read by a prompt,
duplicates and risky emails are held back, overdue documents become one **draft** chase email per counterparty
(a person sends it), and a Teams agent answers "what's outstanding on T-2041?". It starts with a scored list of
automation opportunities and ends with a handover pack, because the brief asked for both.
Built for a fictional desk, `contoso-commodities.example`.

> Everything here is fictional: the desk, counterparties, trades, vessels and emails. No real mail is needed to build or test it.

## What's inside
| Path | What it is |
|---|---|
| `data/opportunities.csv` | 8 desk processes with frequency, minutes, error impact, sensitivity and judgement |
| `data/trades.csv` | 6 open trades (CIF / CFR / FOB, LC / CAD / TT) |
| `data/doc_rules.csv` | Which documents each trade needs and when (editable rules, not flow logic) |
| `data/mailbox.json` | 9 test emails: documents, a forwarded duplicate, a newsletter, an amendment, a bank-detail change with an injected instruction, a "sent last week" mention with no file |
| `prompts/extract-trade-email.md` | Prompt text, JSON schema and what the flow does with each answer |
| `agent/instructions.md` | CHASE agent instructions (read and draft only) |
| `docs/build-notes.md` | 5-day plan, test mailbox approach, lists, the three agent flows, billing notes |
| `docs/handover.md` | Handover template: components, owners, common changes, never-automated list |
| `scripts/chase.py` | Offline twin: `score`, `classify`, `checklist`, `drafts`, `confirm`, `all` |
| `out/` | `opportunities-ranked.md`, `events.json`, `checklist.csv`, `chase-drafts.md`, `confirmation-T-2041.docx` |
| `tests/test_chase.py` | 6 tests |
| `architecture.*` | Diagram (PNG / SVG / editable DOT); `scripts/diagram.py` redraws it |

## How to use
1. `python scripts/chase.py score` → ranked opportunities (bank-detail changes stay manual)
2. `python scripts/chase.py classify` → 5 logged, 1 duplicate, 1 ignored, 1 amendment routed, 1 held for a person
3. `python scripts/chase.py checklist --today 2027-03-15` → 35 documents: 11 received, 9 overdue, 3 due soon
4. `python scripts/chase.py drafts` → 3 draft chase emails, one per counterparty
5. `python -m pytest tests` → 6 passed
6. In a trial tenant: create the lists from `docs/build-notes.md`, add the prompt, build the three agent flows and the agent.

`chase.py` uses the standard library (plus `python-docx` for `confirm`). Its rule-based classifier is a stand-in so
you can test matching, duplicates and the checklist without spending Copilot Credits; the real build uses the prompt.
Checked on Microsoft Learn on 14 Dec 2026: image or document inputs aren't supported for prompts added as tools on an
agent (use the prompt inside an agent flow), agent flows are billed per action in Copilot Studio, and autonomous runs
are billed even for Microsoft 365 Copilot users. The flows and prompt are untested samples.
