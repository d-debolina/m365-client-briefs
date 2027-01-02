# WRENCH Dataverse schema (solution prefix `wrn_`)

| Table | Key columns | Notes |
|---|---|---|
| `wrn_site` | name, region (choice) | 6 fictional sites in `data/sites.csv` |
| `wrn_asset` | asset id (alternate key), site (lookup), type, category (lookup), installed, replacement value (currency), condition (choice), QR payload | QR payload format: `WRENCH\|S01\|A-0001` |
| `wrn_category` | code, name, group (Reactive / Urgent / Planned / Project), SLA hours | `data/categories.csv` |
| `wrn_request` | site, asset, description, photo (image), channel (choice), category (lookup), AI category, AI confidence, possible duplicate of (self lookup), estimated cost, status (choice), SLA due, assigned to | the heart of the system |
| `wrn_workorder` | request (lookup), team / contractor, planned start, completed on, actual cost, notes | created by the approval flow |
| `wrn_project` | site, title, phase (choice), start, end, budget, forecast | capital projects; a request in group *Project* can become one |
| `wrn_budget` | site, fiscal year, annual budget, committed (rollup of approved work orders), spent (rollup of completed) | drives the cash-flow page |
| `wrn_risk` | site, asset, type (operational / financial / safety / regulatory), likelihood, impact, score (formula), owner | risk register |

## Status values (`wrn_request.status`)
Submitted → Pending approval → Approved → In progress → Completed, plus On hold, Cancelled and Overdue
(Overdue is a calculated flag: `now > SLA due` and the status is not Completed or Cancelled).

## Security roles
- **WRENCH Requester**: create own requests, read own requests. Works for any staff member.
- **WRENCH Technician**: read and update work orders assigned to their team (team-owned records).
- **WRENCH Facilities Manager**: everything in their region (business unit per region).
- **WRENCH Finance**: read budgets, work orders and projects, no edit on requests.

## Duplicate detection
Dataverse duplicate detection rules (Power Platform admin center → environment → Settings → Data management)
work for the model-driven app and imports. The canvas app and the flows don't show the duplicate warning,
so WRENCH also runs its own check in the intake flow (same asset, open request, last 7 days, similar text).
