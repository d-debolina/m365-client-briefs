# Day 63 · CRATE – Catalogue, Rebuild, Apps, Transfer, Exit

**Replacing a long-running Microsoft Access order entry and shipping database with Dataverse and Power Apps.**
A fictional garden supplies wholesaler, **Fabrikam Supply**, has run its orders on `FabrikamOrders.accdb` for years:
customers, products, orders, order lines and shipments, plus forms, reports, a nightly macro and VBA rules hidden in
form events. CRATE does the part most Access replacements skip: it **catalogues** everything first, maps every column
type and every VBA rule to a Power Platform home, checks the data before it moves, and gives you the numbers to
reconcile after the load.

> Everything here is fictional: companies, emails, products, orders. Use a trial tenant.

## What's inside
| Path | What it is |
|---|---|
| `data/access_schema.json` | simplified Database Documenter export: 5 tables, 33 columns, 4 queries, 5 forms, 3 reports, 7 VBA/macro rules |
| `data/customers.csv` … `shipments.csv` | 20 customers, 15 products, 120 orders, 320 lines, shipments; with planted problems (duplicate customer code, orphan line, out-of-range Float, 7-decimal weight, stale stored total) |
| `scripts/crate.py` | offline pre-flight: catalogue, type mapping, rule mapping, data checks, load files, reconciliation |
| `scripts/make_data.py` | regenerates the data |
| `scripts/diagram.py` | redraws the architecture with `tools/diagrams.py` |
| `docs/dataverse-schema.md` | target tables, alternate keys, autonumber |
| `docs/cutover-checklist.md` | before / dry run / cut-over weekend / after |
| `out/` | `inventory-report.md`, `type-mapping.csv`, `rule-mapping.csv`, `reconciliation.csv`, `load/*.csv` |
| `tests/test_crate.py` | 5 tests |
| `architecture.*` | diagram (PNG / SVG / editable DOT) |

## How to use
1. `python scripts/crate.py` → *NOT READY*: 2 column types to fix (OLE Object, Rich Text), 3 blocking data issues,
   2 warnings, 7 of 7 rules mapped
2. Fix the planted problems in `data/` (or in your own export) and run it again
3. `python -m pytest tests` → 5 passed

Standard library only. Checked on Microsoft Learn on 19 Dec 2026: Access can still export tables to Dataverse and keep
them as linked tables; OLE Object, Rich Text and Calculated fields don't migrate (calculated fields arrive as the last
value); Float keeps 5 decimals within ±100 bn; Large Number becomes BigInt, which Power Apps can't display; unique
indexes don't become alternate keys; autonumber seeds don't travel with a solution; custom pages in model-driven apps are
GA (preview in Teams and mobile); the Word template action is premium. Power Apps Premium is $20 per user/month, rising
to $22 for terms that start on or after 1 Jan 2027 (US list, 19 Dec 2026).
