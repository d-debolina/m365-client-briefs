# Day 42 · VETTED – Verify, Expiries, Training, Timely alerts, Employee files, Dashboard

A starter kit for an **HR compliance system for a home care agency** on SharePoint, Power Apps and Power Automate,
using only the licences most small organisations already have (standard connectors): digital employee files,
applications, onboarding, background-check and right-to-work tracking, training expiry, daily alerts and a dashboard.
Built for a fictional agency (**Contoso Home Care**).

> All people, IDs, emails and dates are fictional. Don't load real employee data into a demo tenant.

## What's inside
| Path | What it is |
|---|---|
| `data/requirements.csv` | 20 rules: role × document, validity, reminder window, blocking or not |
| `data/employees.csv` | 20 staff (care workers, senior care workers, office), one new starter |
| `data/documents.csv` | 146 document records with issue/expiry dates and verification state |
| `data/compliance_snapshot.csv` | Output of `vetted.py` (one row per employee × requirement) |
| `scripts/vetted.py` | The status and "cleared to work" rules the daily flow applies |
| `scripts/make_sample_data.py` | (Re)creates the data (demo date 17 May 2027) |
| `docs/sharepoint-structure.md` | Lists, library, columns, permissions |
| `docs/flows.md` | Intake, verify, daily check, onboarding flows |
| `docs/app-and-dashboard.md` | Canvas app screens, formulas, delegation notes |
| `docs/permissions-and-retention.md` | Least privilege, labels, retention, audit |
| `tests/test_vetted.py` | 10 tests (missing, pending, expired, expiring window, renewals, blocking) |
| `architecture.*` | Diagram (PNG / SVG / editable DOT) |

## How to use
1. `python scripts/make_sample_data.py`
2. `python scripts/vetted.py` (or `--today 2027-06-01`) → status counts and who is not cleared to work
3. `python -m pytest tests`
4. Build the lists and library from `docs/sharepoint-structure.md`, import the CSVs, then build the flows and the app.

Features and prices were checked on Microsoft Learn and Microsoft's pages on 4 Dec 2026; re-check them before you publish or quote.
