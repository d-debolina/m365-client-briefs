# Day 45 · GAUGE – Gates, Approvals, Updates, Grounded Evidence

A kit for setting up a **scheduled Microsoft 365 Copilot agent** that gives a project manager a daily brief
and a weekly check of the next approval gate, using only their own email, Teams chats and meetings, and
project files. No admin rights, no Power Automate, no code in the tenant.

The repo part is the *test kit*: a playbook as data, sample evidence (including a "sounds good" that must
**not** count as approval), a reference gate check that produces the known-good answer, and a character
budget check for the instructions and prompts.

> Everything here is fictional: the project (Contoso Field Service Portal), the people and the messages.

## What's inside
| Path | What it is |
|---|---|
| `prompts/agent-instructions.md` | Paste into Agent Builder → Configure → Instructions (under 8,000 characters) |
| `prompts/daily-brief.md` | Short daily scheduled prompt |
| `prompts/weekly-gate.md` | Short weekly scheduled prompt |
| `data/playbook.json` | Three gates with criteria, approvers and plays (IDs on everything) |
| `data/evidence.json` | Five fictional emails / chats / transcripts / files |
| `data/project_state.json`, `data/status.json` | Current gate and status values |
| `docs/playbook-format.md` | How to write one playbook file per gate so the assistant can check it |
| `docs/gate-state.md` | The small file the PM edits to track the current gate |
| `docs/answers-template.md` | The 1–2 page "written answers" deliverable, as a template |
| `docs/sample-gate-report.md` | Output of the reference gate check |
| `scripts/make_sample_data.py` | (Re)creates the data |
| `scripts/gate_check.py` | Reference gate check: Met / Not met / Unable to verify + plays by ID (exit 1 while anything is open) |
| `scripts/char_budget.py` | Checks instructions and prompts against their budgets |
| `scripts/draw_architecture.py` | Redraws the diagram with the series styling |
| `tests/test_gauge.py` | 8 tests |
| `architecture.*` | Diagram (PNG / SVG / editable DOT) |

## How to use
1. `python scripts/make_sample_data.py`
2. `python scripts/gate_check.py` → G2: 2 of 4 criteria met; the business owner's "Sounds good" is *Unable to verify* and play P-G2-2 is recommended
3. `python scripts/char_budget.py`
4. `python -m pytest tests`
5. Build the agent with `prompts/agent-instructions.md`, schedule the two prompts, and compare the agent's weekly answer with `docs/sample-gate-report.md`.

Features, limits and prices were checked on Microsoft Learn and Microsoft's pricing pages on 6 Dec 2026;
re-check before you publish or quote. The Power Automate-based (legacy) scheduled prompts stop running after 31 Dec 2026.
