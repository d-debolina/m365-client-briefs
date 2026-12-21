# Day 66 · SPANNER – Sync, Permissions, Allocations, No-signal, No-duplicates, Environments, Reconciliation

**Rescuing an engineer app that spans Power Apps, Dataverse, Power Automate, Business Central and SharePoint.** A fictional
lift-maintenance company, **Contoso Lifts**, sends jobs from Business Central to engineers' phones. The app exists, but
rows appear twice, some postings go missing, two engineers on one order confuse the status, and Live behaves differently
from Test. SPANNER fixes the rules first and tests them offline, before anyone touches the tenant.

> Everything here is fictional. The flow steps and Power Fx are design notes, not an exported solution: build and test
> them in your own environment.

## What's inside
| Path | What it is |
|---|---|
| `data/bc_service_lines.csv`, `data/dv_service_lines.csv` | what Business Central sends (with one repeat and one blank key) and what Dataverse already has |
| `data/allocations.csv` | 6 allocations, several per order, one overlap |
| `data/submissions.csv` | 7 arrivals: one repeated, one without signature, one for an unknown allocation |
| `data/bc_posted.csv` | what was really posted: one double, one missing, one wrong quantity |
| `data/environments.json` | variables, connections and flow states in Test and Live |
| `scripts/spanner.py` | offline twin: sync, allocation status, post-once, reconciliation, Test vs Live check |
| `scripts/make_data.py`, `scripts/diagram.py` | regenerate the data and the diagram |
| `docs/data-model.md` | tables, alternate keys, security roles |
| `docs/flows.md` | the four flows, step by step |
| `docs/power-fx.md` | formulas for an offline-safe submission |
| `docs/test-script.csv` | 12 end-to-end tests |
| `tests/test_spanner.py` | 5 tests |
| `architecture.*` | diagram (PNG / SVG / editable DOT) |

## How to use
1. `python scripts/spanner.py` → 2 lines created, 1 updated, 1 rejected; 4 submissions to post, 1 duplicate skipped, 2 held;
   3 reconciliation differences; 6 Test vs Live differences (results in `out/`)
2. Fix a row in `data/` and run it again
3. `python -m pytest tests` → 5 passed

Standard library only. Checked on Microsoft Learn on 21 Dec 2026: canvas offline limits (no flows, no non-Dataverse
connectors, no virtual tables), canvas sync is column by column with the last update winning, sync errors land in the
*Sync Errors* table, alternate key rules, "at-least-once" triggers and idempotent flows, the Business Central connector's
1,000-changes-in-30-seconds limit and missing service principal support, connection references and environment variables
in pipelines, and Business Central's built-in Field Service integration.
