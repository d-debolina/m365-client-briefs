# Day 41 · DEED – Discover, Extract, Evidence, Deliver

A starter kit for an **appraisal pre-production agent** on Microsoft 365 and Power Platform: collect property facts
from several sources, keep every source file with a hash, reconcile values with explicit rules, and send anything
missing or conflicting to a person instead of guessing. Built for a fictional commercial appraisal firm
(**Fabrikam Valuation Partners**) and fictional counties and properties.

> All companies, parcels, addresses, owners, values and URLs here are fictional. Nothing is real public-record data.

## What's inside
| Path | What it is |
|---|---|
| `data/assignments.csv` | 5 assignments (industrial, medical office, retail, flex, office) |
| `data/source_registry.csv` | 5 sources and how each is reached: API, download, computer use, licensed export |
| `data/field_rules.csv` | 9 fields with type, required flag, tolerance and source priority |
| `data/candidates.json` | 48 extracted values with evidence paths and confidence, incl. conflicts, a missing field and a bad OCR date |
| `scripts/reconcile.py` | Accept / exception rules the flow implements (never guesses) |
| `scripts/evidence_name.py` | File-naming convention + SHA-256 for the evidence log |
| `scripts/make_sample_data.py` | (Re)creates the data |
| `docs/extraction-prompt.md` | AI prompt with JSON output: value + page + quote + confidence |
| `docs/computer-use-instructions.md` | Computer use tool for a portal with no API, with guard rails |
| `docs/sharepoint-structure.md` | Lists, library, columns, naming and lock-down |
| `docs/agent-instructions.md` | "Ask DEED" Copilot Studio agent for appraisers |
| `tests/test_deed.py` | 8 tests (agreement, tolerance, conflicts, missing, bad dates, naming) |
| `architecture.*` | Diagram (PNG / SVG / editable DOT) |

## How to use
1. `python scripts/make_sample_data.py`
2. `python scripts/reconcile.py` → 37 accepted, 5 exceptions
3. `python -m pytest tests`
4. Create the SharePoint lists and library from `docs/sharepoint-structure.md`, then build the flow and agent.

Features, preview flags and prices were checked on Microsoft Learn and Microsoft's pricing pages on 3 Dec 2026; re-check them.
