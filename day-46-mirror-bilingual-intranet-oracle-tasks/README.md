# Day 46 · MIRROR – Multilingual Intranet, Right-to-left, Read-only approvals, One sign-in, Roll-out

A starter kit for a **bilingual (Arabic RTL + English) SharePoint Online intranet** with one custom piece:
an SPFx web part that shows **each manager's own pending Oracle Fusion approvals**, read-only, through a small
Azure Function protected by Microsoft Entra ID. Built for a fictional organisation, **Fabrikam Holdings**.

> Everything here is fictional: no real tenant, Oracle pod, person or task.

## What's inside
| Path | What it is |
|---|---|
| `data/intranet_ia.json` | Home site sections (EN purpose + AR title), 5 department sites, global navigation |
| `data/user_map.csv` | Entra UPN → Oracle username (6 people, incl. one without Oracle and one with nothing pending) |
| `data/oracle_tasks_mock.json` | 21 mock approvals (19 pending, 1 completed, 1 withdrawn) |
| `api/mirror_core.py` | Caller from Easy Auth header, user mapping, own-tasks filter, field trimming |
| `api/function_app.py` | Azure Functions (Python v2) `GET /api/my-tasks`, mock or Oracle mode |
| `spfx/MyOracleTasksWebPart.ts` | Key web part code: AadHttpClient, RTL `dir`, locale dates, safe HTML |
| `spfx/package-solution.snippet.json` | `webApiPermissionRequests` entry to approve on the API access page |
| `spfx/loc/strings.js` | English and Arabic strings (get a native speaker to review) |
| `docs/department-site-script.json` | Site script for the 5 department sites (placeholders marked `<…>`) |
| `docs/oracle-identity.md` | Three ways to call Oracle "as the manager", and which to pick |
| `docs/rtl-and-uat-checklist.md` | Language set-up, RTL tests, web part tests, launch |
| `scripts/make_sample_data.py` | (Re)creates the data |
| `scripts/diagram.py` | Redraws the architecture |
| `tests/test_mirror.py` | 8 tests (own tasks only, trimmed fields, 401 without principal, empty states) |
| `architecture.*` | Diagram (PNG / SVG / editable DOT) |

## How to use
1. `python scripts/make_sample_data.py`
2. `python -m pytest tests` → 8 passed
3. Run the function locally (`func start` in `api/`, `MIRROR_MODE=mock`) behind Easy Auth in Azure, or test `mirror_core` directly.
4. Scaffold an SPFx 1.24 web part (No framework), drop in the key code and strings, add the permission request, deploy, approve on **API access**.
5. Work through `docs/rtl-and-uat-checklist.md` with one Arabic-profile and one English-profile test user.

Features, versions and prices were checked on Microsoft Learn and Microsoft's pricing pages on 7 Dec 2026; re-check before you publish or quote.
