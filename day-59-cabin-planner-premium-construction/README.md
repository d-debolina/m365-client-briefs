# Day 59 · CABIN – Critical path, Alerts, Binders, Invited guests, Next-phase agents

**Planner Premium for two cottage builds**: one Timeline per build (the only schedule view, no custom Gantt), phases,
finish-to-start dependencies, milestones and site-closed days; a Teams team and a SharePoint library per build;
Decisions, Delays and Participants lists; flows that send daily reminders, a weekly status (a team version and an
owner version), decision follow-ups and a weekly CSV backup; external owners and trades get email, not plan access;
and a Phase 2 agent design. Built for a fictional builder, **Northwind Cottages** (`northwind-cottages.example`).

> Everything here is fictional: the company, projects, people and email addresses.

## What's inside
| Path | What it is |
|---|---|
| `data/tasks.csv` | 26 tasks per build (phases, durations, predecessors, milestones, assignee role) |
| `data/projects.csv`, `data/calendar.csv` | start dates and site-closed days |
| `data/delays.csv` | 3 delays (an inspection, a supplier, rock in the excavation) |
| `data/decisions.csv`, `data/participants.csv`, `data/progress.csv` | 5 owner/PM decisions, 9 participants, % complete on 14 Jun 2027 |
| `docs/build-notes.md` | licensing facts, build steps, AI-ready checklist, test plan |
| `flows/flow-specs.md` | 4 flows + the backup routine (Dataverse *List rows*, read only) |
| `agent/phase2-agent.md` | Phase 2 agent: sources, instructions, 4 test questions with expected answers |
| `scripts/cabin.py` | offline twin: `schedule`, `delay`, `reminders`, `weekly`, `all --today 2027-06-14` |
| `scripts/make_data.py` | regenerates the CSVs |
| `out/` | `schedule-lakeview.csv`, `schedule-pinecrest.csv`, `delay-impact.md`, `reminders-2027-06-14.md`, `weekly-2027-06-14.md` |
| `tests/test_cabin.py` | 5 tests |
| `architecture.*` | diagram (PNG / SVG / editable DOT); `scripts/diagram.py` redraws it |

## How to use
1. `python scripts/cabin.py schedule` → Lakeview handover 16 Jul 2027, Pinecrest 24 Aug 2027 (baseline)
2. `python scripts/cabin.py delay` → Lakeview +4 working days (the inspection is critical; the 8-day window delay is
   absorbed by 13 days of float), Pinecrest +3
3. `python scripts/cabin.py reminders --today 2027-06-14` → 3 overdue tasks, 1 starting soon, 2 decisions due
4. `python scripts/cabin.py weekly --today 2027-06-14` → owner email without internal change orders
5. `python -m pytest tests` → 5 passed

Standard library only. Checked on Microsoft Learn on 16 Dec 2026: the Timeline (Gantt) view needs Planner Plan 1 or
Planner and Project Plan 3; critical path and baselines need Plan 3; premium plans live in Dataverse and aren't in the
Planner API in Microsoft Graph; the default environment doesn't support Dataverse backup and restore; the Planner MCP
Server is listed for Microsoft 365 Copilot users. The flows are specs, not tested exports.
