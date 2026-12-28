# Day 79 · SPEND – Submit, Pre-check, Escalate, Notify, Dashboard

A small team's purchase request system on standard Microsoft 365 licences: a Power Apps canvas app to submit and
track requests, a SharePoint list as the data source, a Power Automate flow for **manager → Finance** approvals with
Teams and email notifications, and a Power BI report for status, spend by department and approval times.

> All data is fictional (Contoso departments, `.example` addresses, invented suppliers).

## What's inside
| Path | What it is |
|---|---|
| `data/purchase-requests.csv` | 40 fictional requests across 5 departments and every status |
| `data/departments.csv` | Department → manager email → monthly budget (approvers live in data, not in the flow) |
| `data/approval-settings.csv` | Finance approver, Finance threshold, reminder and escalation hours |
| `app/list-schema.md` | The three SharePoint lists, columns and permissions |
| `app/power-fx.md` | Key Power Fx: delegable gallery filter, total, submit with validation, status colours |
| `flow/flow-design.md` | The approval flow step by step, with the self-approval guard, reminders and error handling |
| `powerbi/measures.dax` | Approved spend, pending, rejection rate, hours to manager / to approval, budget used |
| `scripts/spend.py` | Rules model: routing, allowed status changes, dashboard numbers → `out/routing.csv`, `out/kpis.json` |
| `tests/test_spend.py` | 6 tests |
| `scripts/make_data.py`, `scripts/diagram.py` | Regenerate the data and the diagram |
| `architecture.*` | Diagram (PNG / SVG / editable DOT) |

## How to use
1. `python scripts/spend.py` → routing for all 40 requests and the KPI numbers the Power BI report should match.
2. `python -m pytest tests` → 6 passed.
3. Create the lists from `app/list-schema.md`, import the CSVs, build the app and flow, then point Power BI at the list.

Checked on Microsoft Learn on 28 Dec 2026: *Start and wait for an approval* supports a Sequential type, but the same
approver can't be assigned to two steps; Power BI Pro allows up to 8 scheduled refreshes a day and SharePoint Online
lists refresh without a gateway; scheduled refresh pauses after two months without report views.
