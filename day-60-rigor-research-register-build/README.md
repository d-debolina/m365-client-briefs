# Day 60 · RIGOR – Registers, Integrity, Governance, Orchestrated flows, Release

**Building a governed research register on SharePoint Lists and Power Automate from an approved spec, without redesigning it.**
A fictional research institute, **Contoso Health Research Institute** (`contoso-research.example`), hands over a build
workbook: one main register with 74 fields, nine supporting registers, a document library with nine folders,
84 views, reference numbering, eight flows and a role matrix. RIGOR validates that workbook first (Milestone 1), then
generates a provisioning script and a UAT script from it.

> Everything here is fictional and synthetic. Never put patient-identifiable data in SharePoint Lists.

## What's inside
| Path | What it is |
|---|---|
| `data/lists.csv`, `data/fields.csv`, `data/views.csv` | the "approved workbook": 10 lists, 115 fields (74 in the main register), 84 views |
| `data/library_folders.csv`, `data/numbering.csv`, `data/roles.csv`, `data/flows.csv` | folders, reference patterns, role matrix, eight flows |
| `data/research_register_sample.csv`, `data/investigators.csv` | 25 synthetic projects, 8 synthetic investigators |
| `docs/build-notes.md` | validation rules, numbering, flow pattern (try/catch), access, risks |
| `scripts/rigor.py` | `validate`, `provision`, `uat`, `all` |
| `scripts/make_data.py` | regenerates the CSVs |
| `out/` | `validation-report.md`, `validation-findings.csv`, `provision.ps1`, `uat-script.csv` |
| `tests/test_rigor.py` | 5 tests |
| `architecture.*` | diagram (PNG / SVG / editable DOT); `scripts/diagram.py` redraws it |

## How to use
1. `python scripts/rigor.py validate` → 21 findings: **1 High** (a view with 13 lookup joins, over the limit of 12),
   7 Medium (non-indexed or "contains" filters on the main register), 12 Low, 1 Info (confidential items)
2. `python scripts/rigor.py provision` → `out/provision.ps1`, a PnP PowerShell sample (untested; dev site first)
3. `python scripts/rigor.py uat` → 25 UAT steps: happy and failure path per flow, one per role, numbering, data rule
4. `python -m pytest tests` → 5 passed

Standard library only. Checked on Microsoft Learn on 17 Dec 2026: list view threshold 5,000 items; list view lookup
threshold 12 joins; unique security scopes limit 50,000 per list; Microsoft 365 licences give 6,000 Power Platform
requests per user per 24 hours (Power Automate Premium 40,000); try/catch with scopes and "run after".
