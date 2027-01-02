# Day 87 · WRENCH – Work orders, Requests by QR, Estates, Notifications, Cash flow, Hazards

An organisation with several sites wants one facilities system: maintenance requests from a phone by scanning
a QR code, approvals that create work orders, preventive maintenance and capital projects, budgets and cash
flow, a risk register, search across everything, dashboards, and AI that sorts requests and spots duplicates.
WRENCH does it on Power Platform: a canvas app for staff, a model-driven hub for the facilities team,
Dataverse, four cloud flows, one AI prompt and Power BI.

> All data is fictional (Contoso / Fabrikam / Northwind-style sites). No real organisation, people or assets.

## What's inside
| Path | What it is |
|---|---|
| `data/sites.csv`, `data/assets.csv` | 6 sites, 30 assets with QR payloads (`WRENCH\|S01\|A-0001`) |
| `data/qr-labels.csv` | Label text + payload to print as QR codes |
| `data/categories.csv` | 9 categories with SLA hours and baseline keywords |
| `data/requests.csv` | 42 requests with the true category, including deliberate duplicates |
| `data/budgets.csv`, `data/rules.json` | Site budgets; approval tiers, duplicate window, budget warning ratio |
| `docs/schema.md` | Dataverse tables, statuses, security roles, duplicate detection notes |
| `docs/ai-and-flows.md` | Barcode reader `OnScan` formula, the AI prompt, the four flows, search, dashboards |
| `scripts/wrench_rules.py` | QR parsing, keyword baseline classifier, duplicate check, approval routing, SLA, budget flags → `out/triage-report.md` |
| `tests/test_wrench.py` | 7 tests |
| `scripts/make_data.py`, `scripts/diagram.py` | Regenerate the data and the diagram |
| `architecture.*` | Diagram (PNG / SVG / editable DOT) |

## How to use
1. `python scripts/make_data.py` → the CSV files and `rules.json`.
2. `python scripts/wrench_rules.py` → baseline agrees with the true category on 40 of 42; flags the duplicates
   of REQ-0005; lists sites over the budget warning ratio.
3. `python -m pytest tests` → 7 passed.
4. Import the CSVs into Dataverse (Import → Import data from Excel/CSV), build the app from `docs/`.

Checked on Microsoft Learn on 2 Jan 2027: the barcode reader control works in Power Apps mobile on Android,
iOS and Windows, not in a web browser. AI Builder prompts and models run on Copilot Credits when there are no
AI Builder credits; new customers can't buy AI Builder capacity and AI Builder trials are discontinued.
Dataverse duplicate detection rules are limited to five published rules per table.
