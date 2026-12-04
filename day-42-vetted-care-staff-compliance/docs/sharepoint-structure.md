# VETTED · SharePoint structure

One private site: **HR Compliance** (team site, no Microsoft 365 group guests, external sharing **off**).

## Lists
### Employees
| Column | Type | Notes |
|---|---|---|
| Title | Single line | Employee ID, e.g. `EMP-1001` (enforce unique values) |
| FullName | Single line | |
| Role | Choice | Care worker · Senior care worker · Office staff |
| Team | Choice | North · South · East · Office |
| Manager | Person | Gets the expiry digest for their team |
| StartDate | Date | |
| Status | Choice | Applicant · Onboarding · Active · Leaver |
| ClearedToWork | Yes/No | **Written only by the daily flow** (hide from the edit form) |
| ClearanceCheckedOn | Date and time | Written by the daily flow |

### Requirements (the rule table HR edits, no code changes)
Role (Choice) · DocType (Single line) · Category (Choice: Vetting, Contract, Training) · ValidityMonths (Number, 0 = no expiry) · RemindDays (Number) · Blocking (Yes/No).
Import `data/requirements.csv`.

### Compliance Register (one row per employee × requirement, rebuilt by the flow)
Title (`EMP-1001 · Safeguarding`) · Employee (Lookup → Employees) · DocType · Status (Choice: Valid, Expiring, Expired, Missing, Pending review) · Expiry (Date) · Blocking (Yes/No) · LastAlerted (Date).
Use a **list view formatted with colours** per Status. This is what the app and the dashboard read.

## Library: Employee Files
- Folder per employee: `Employee Files/EMP-1001/` with subfolders `Vetting`, `Contract`, `Training`.
- Columns: Employee (Lookup), DocType (Choice), Issued (Date), Expiry (Date), Verification (Choice: Pending review, Verified, Rejected), VerifiedBy (Person), VerifiedOn (Date).
- Versioning on, **require check out off**, content approval off (Verification column does the job).
- Break inheritance once at library level: HR Admins = Full control · HR Officers = Contribute · Managers = no access (they see status in the app, never the files).
- File name: `EMP-1001_Background-check_2026-09-14.pdf` (the flow renames uploads).

## Why lists and not Dataverse?
Twenty to two hundred staff, everything inside Microsoft 365, "no unnecessary third-party subscriptions": SharePoint + standard connectors keeps every user on the licence they already have. Move to Dataverse if you need row-level security per team or a full audit trail on every field.
