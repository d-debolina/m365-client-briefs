# Day 76 · CHALK – Collect, Harmonise, Aggregate, Lock down, Know

A participation reporting service for a schools programme: a Fabric pipeline pulls a paged REST API into a
lakehouse, a notebook runs data quality checks (bad rows are quarantined with a reason, never dropped) and
builds a star schema, and one Power BI semantic model serves five audiences – programme team, area leads,
school leads and delivery partners through dynamic row-level security, and funders through an aggregate
report with small numbers suppressed.

> All data is synthetic: pseudonymous pupil IDs only (no names, no dates of birth), invented schools,
> partners and `.example` accounts. Real pupil data never belongs in a demo or a developer's tenant.

## What's inside
| Path | What it is |
|---|---|
| `data/api/page-1.json` … `page-8.json` | 3,877 attendance rows as a paged API (`value` + `nextLink`), 8 rows broken on purpose |
| `data/schools.csv`, `pupils.csv`, `activities.csv`, `partners.csv` | Reference data (12 schools in 3 areas, 360 pupils, 8 activities, 3 partners) |
| `data/security.csv` | The RLS mapping table: user → audience → scope |
| `pipeline/pipeline-design.md` | Fabric items, Copy activity pagination, notebook rules, refresh, audiences |
| `dax/measures.dax` | Participants, hours, target-group share, suppressed count, data health |
| `dax/rls-roles.dax` | One dynamic role filtering `dim_school` and `dim_activity` by `USERPRINCIPALNAME()` |
| `scripts/chalk.py` | Teaching model → `out/star/*.csv`, `out/quarantine.csv`, `out/funder-export.csv`, `out/dq-report.md`, `out/rls-check.md` |
| `scripts/make_data.py` | Regenerates the data |
| `tests/test_chalk.py` | 6 tests (all pages read, quarantine with reasons, no orphan keys, nested RLS scopes + unmapped sees nothing, funder sees only suppressed aggregates, repeatable) |
| `architecture.*` | Diagram (PNG / SVG / editable DOT); `scripts/diagram.py` redraws it |

## How to use
1. `python scripts/chalk.py` → 8 pages, 3,869 rows loaded, 8 quarantined across 6 reasons.
2. `python -m pytest tests` → 6 passed.
3. In a Fabric trial: create the lakehouse, upload `data/` (or point the Copy activity at your own test API),
   port the rules to a notebook, load the star CSVs into Power BI Desktop, add the measures and role, publish,
   and check each audience with **Test as role**.

Checked on Microsoft Learn on 26 Dec 2026: REST copy activity pagination rules (not for a top-level JSON array);
RLS applies only to Viewers (not Admin/Member/Contributor) and not to service principals; Direct Lake supports
RLS; F SKUs below F64 need Pro/PPU for every viewer; Fabric trial is 60 days; capacities can be paused;
Fabric on-demand billing (F0) is preview.
