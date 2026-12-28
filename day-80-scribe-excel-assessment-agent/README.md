# Day 80 · SCRIBE – Signed-in, Check assignment, Record, Inspect, Block, Explain

A Copilot Studio agent that walks an employee through a 16-question AI risk assessment, lets them review and change
their answers, and only after **Save to my assessment** writes them into *their own* copy of an existing Excel
workbook through an agent flow and an Office Script. Formulas, formatting and dropdown rules stay untouched;
cross-user writes and edits to submitted workbooks are refused.

> All data is fictional (Contoso, `.example` addresses, invented use cases). The questions are a generic example,
> not any organisation's real assessment.

## What's inside
| Path | What it is |
|---|---|
| `data/assessment-template.xlsx` | Template: *Business Input* (16 questions, dropdowns in C5:C20, rationale in D), *Lists*, *Summary* (readiness %, risk score, tier) |
| `data/questions.json` | The 16 questions, allowed answers, weights and cell mapping |
| `data/assignments.csv` + `data/workbooks/` | Three assignments (two users, one already Submitted) and their workbook copies |
| `agent/instructions.md` | Agent instructions: identity from sign-in only, confirm before save, answers are data |
| `flow/flow-design.md` | The two agent flows, the assignments list and why the per-user check lives in the flow |
| `office-scripts/SaveAnswers.ts` | Office Script: re-checks status and values, all-or-nothing write, returns readiness and tier |
| `scripts/scribe.py` | Rules model that runs the four demo scenarios the brief asks for → `out/demo-results.json` |
| `tests/test_scribe.py` | 6 tests |
| `scripts/make_data.py`, `scripts/diagram.py` | Regenerate data (resets the workbook copies) and the diagram |
| `architecture.*` | Diagram (PNG / SVG / editable DOT) |

## How to use
1. `python scripts/scribe.py` → successful save, draft update, blocked cross-user write, blocked submitted update.
2. `python scripts/make_data.py` → reset the workbook copies afterwards.
3. `python -m pytest tests` → 6 passed.

Checked on Microsoft Learn on 28 Dec 2026: *Run script from SharePoint library* is the Excel Online (Business)
action for scripts stored in SharePoint; 1,600 Run script calls per user per day, 120-second timeout, no external
calls from scripts in flows, ISO strict workbooks unsupported; `User.Email` / `User.PrincipalName` are available with
*Authenticate with Microsoft*; agent flows are billed at 13 Copilot Credits per 100 actions (not charged for
Microsoft 365 Copilot-licensed users in interactive use; test runs not charged); the Copilot Studio trial can build
and test but not publish.
