# Day 69 · PANEL – Prompt, Assemble, Nudge, Evaluate, Log

Interview feedback without chasing people by email: interviewers fill in one **Microsoft Forms** form, the answers
land in a **SharePoint list** with tight permissions, **Power Automate** nudges anyone who's late in **Teams**
(24 h, 48 h, then HR), and the hiring manager gets **one summary per candidate** once the whole panel has replied.
Standard connectors only, so a normal Microsoft 365 licence covers it.

> Everything here is fictional: candidates, roles, people and scores.

## What's inside
| Path | What it is |
|---|---|
| `data/interviews.csv` | 12 rows: who sat on which panel (the `Interviews` list) |
| `data/feedback-responses.csv` | 8 responses that already came back through the form |
| `docs/form-and-lists.md` | The 7 form questions, both list schemas and the permission model |
| `flow/flow-design.md` | Flow 1 Capture · Flow 2 Nudge · Flow 3 Consolidate, step by step |
| `flow/reminder-card.json` | Adaptive Card for the Teams reminder (Open URL button only) |
| `scripts/panel.py` | Teaching model of the rules: `nudge`, `consolidate`, `all` |
| `out/` | Generated reminders, waiting list and summaries |
| `tests/test_panel.py` | 5 tests |
| `architecture.*` | Diagram (PNG / SVG / editable DOT); `scripts/diagram.py` redraws it |

## How to use
1. `python scripts/panel.py all --now 2027-03-03T12:00` → 2 reminders due · 2 interviews complete and summarised · 3 still waiting.
2. Open `out/summary-INT-1003.md`: the panel was split between Hold and Hire, and the summary says so.
3. `python -m pytest tests` → 5 passed.
4. In a trial tenant: create the form and lists from `docs/form-and-lists.md`, then build the flows from `flow/flow-design.md`.

The script is a teaching model of the rules, not Power Automate. Checked on Microsoft Learn on 23 Dec 2026:
group forms don't show in the Forms trigger drop-down (paste the form ID); Adaptive Cards posted without a
*wait for a response* action can only use Open URL buttons; Microsoft 365 licences include standard connectors only
(Forms, SharePoint, Teams, Outlook and Office 365 Users are standard).
