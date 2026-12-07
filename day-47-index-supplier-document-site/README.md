# Day 47 · INDEX – Identify, Name, Describe, Expose, eXamine

A kit for finishing a **supplier document management site in SharePoint Online**: site columns, two content types,
a Suppliers lookup list, three libraries (one with confidential pricing), 20 saved views, a naming standard,
governance, and an **acceptance check** that tests findability and permissions before you hand over.
Built for a fictional manufacturer, **Tailspin Packaging**.

> Everything here is fictional: suppliers, people, stock numbers and prices.

## What's inside
| Path | What it is |
|---|---|
| `data/suppliers.csv` | 52 suppliers (the lookup source) |
| `data/site_columns.csv` | 12 site columns with type, required, applies-to and index flags |
| `data/content_types.json` | Supplier Commercial Document / Supplier Technical Document and their libraries |
| `data/views.csv` | 20 saved views (filter, group by, sort, columns) |
| `data/permissions_matrix.csv` · `data/test_users.csv` | Groups × libraries, and one test user per group |
| `data/pilot_documents.csv` | 61 pilot documents with metadata (one deliberately badly named) |
| `data/acceptance_tests.csv` | 5 findability + 6 permission tests |
| `scripts/provision-index.ps1` | PnP PowerShell: creates list, columns, content types, libraries, indexes and views from the files above |
| `scripts/check_acceptance.py` | Runs the tests offline, writes `docs/acceptance-report.md`, exit code 1 if anything fails |
| `scripts/make_sample_data.py` · `scripts/diagram.py` | Recreate the data and the diagram |
| `docs/naming-and-governance.md` | One-page naming standard and one-page governance |
| `docs/graph-readiness.md` | Six decisions to make now for the later database / AI integration |
| `docs/handoff-template.md` | What the client gets at the end |
| `tests/test_index.py` | 7 tests |
| `architecture.*` | Diagram (PNG / SVG / editable DOT) |

## How to use
1. `python scripts/make_sample_data.py`
2. `python scripts/check_acceptance.py` → 10 of 11 pass; F04 catches `Price list FINAL (2).pdf`. Fix the name, rerun.
3. `python -m pytest tests` → 7 passed
4. In a DEV site: `./scripts/provision-index.ps1 -SiteUrl <url> -ClientId <your PnP app id>`, then set permissions from the matrix.
5. Run the permission tests for real with one test account per group, and attach the screenshots to the handoff.

Features and limits were checked on Microsoft Learn on 7 Dec 2026; re-check before you publish or quote.
