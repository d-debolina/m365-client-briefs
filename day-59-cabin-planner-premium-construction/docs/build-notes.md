# CABIN build notes

Fictional builder: **Northwind Cottages** (`northwind-cottages.example`), two builds: **Lakeview** and **Pinecrest**.
1 PM maintains both schedules; 8–12 people collaborate (3 internal, the rest owners, trades and an architect).
Checked on Microsoft Learn on 16 Dec 2026. Untested sample: try it in a trial tenant first.

## Licensing facts that shape the design (Planner service description, Dec 2026)
| Feature | Microsoft 365 suite only | Planner Plan 1 | Planner and Project Plan 3 | Microsoft 365 Copilot |
|---|---|---|---|---|
| Timeline (Gantt) view | No | Yes | Yes | No |
| Finish-to-start dependencies | View only | Yes | Yes | Yes |
| Start-to-start / finish-to-finish, lead and lag | View only | View only | Yes | View only |
| Critical path, baselines | No | No | Yes | No |
| Custom calendars (site-closed days) | No | Yes | Yes | No |
| Planner MCP Server | No | No | No | Yes |

- Premium plans are stored in **Dataverse** and are **not** in the Planner API in Microsoft Graph (basic plans only).
- Microsoft 365 E3/E5 and Business Standard/Premium users can update % complete on tasks assigned to them in a premium
  plan; Business Basic users are view-only.
- Basic plans are becoming *unified plans* (late 2026); some premium features, such as dependencies in unified plans,
  are still rolling out, so the Timeline requirement still means a **premium plan** today.
- The default environment, where premium plans usually live, **doesn't support Dataverse backup and restore**.

Recommendation: **Planner Plan 1** for the PM (Timeline, finish-to-start, milestones, custom calendar). Upgrade the PM
to **Plan 3** only if they want critical path and baselines inside Planner. Everyone else keeps their Microsoft 365
licence. External people get email, not plan access.

## Steps
1. **Calendar:** custom calendar with the site-closed days from `data/calendar.csv`.
2. **Plans:** one premium plan per build. Phases from `data/tasks.csv` become summary tasks; milestones have duration 0.
   Enter durations and *Depends on* links exactly as in the CSV. Compare the dates with `out/schedule-*.csv`.
3. **Teams:** one team per build (*CABIN – Lakeview*, *CABIN – Pinecrest*), plan as a tab in the General channel, a
   *Site* channel for photos. The team's SharePoint library gets folders 01 Contract · 02 Drawings · 03 Permits and
   inspections · 04 Decisions · 05 Photos · 06 Handover.
4. **Lists** on each team site: **Decisions**, **Delays**, **Participants** (columns in `data/*.csv`).
5. **External participants:** owners and the architect are invited as guests to the *02 Drawings* and *04 Decisions*
   folders only (Gmail users sign in with a one-time passcode). They aren't added to the team, so the plan stays internal.
6. **Flows:** `flows/flow-specs.md` (daily reminders, weekly status, decision follow-up, delay log, weekly CSV backup).
7. **Admin runbook + training:** how to log a delay, how to change a duration, how to read the Timeline, how to
   restore a file from the library's version history or the weekly CSV.

## AI-ready checklist (for Phase 2)
- Same task names and phase names in both plans (the agent compares them).
- Every decision in the Decisions list, never only in email.
- Every delay in the Delays list with a reason.
- Handover is a milestone in both plans.
- `agent/phase2-agent.md` has the agent design and four test questions with expected answers.

## Test plan
1. `python scripts/cabin.py all --today 2027-06-14` and `python -m pytest tests` (5 tests).
2. In Planner, enter the Lakeview delays (+4 days on the footing inspection, +8 on the window delivery) and check
   that handover moves from 16 Jul to 22 Jul 2027, as in `out/delay-impact.md`.
3. Run F1 and F2 by hand and compare the messages with `out/reminders-2027-06-14.md` and `out/weekly-2027-06-14.md`.
