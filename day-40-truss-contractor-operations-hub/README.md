# Day 40 · TRUSS – Tied Records, Unified Systems, Secure roles

A starter kit for a Power Platform **operations hub** that joins a CRM, a construction project-management
SaaS and an online accounting package through one Dataverse **job registry**, with role workspaces,
a four-level client portal and Power BI with row-level security. Built for a fictional specialty
contractor (**Northwind Restoration**) and fictional owner clients.

> All companies, people, jobs, IDs and amounts here are fictional. Use a trial environment.

## What's inside
| Path | What it is |
|---|---|
| `data/jobs.csv`, `data/external_refs.csv` | 30 jobs and their IDs in each external system (the job registry) |
| `data/portfolios.csv`, `regions.csv`, `properties.csv`, `units.csv` | The four-level hierarchy the portal secures |
| `data/portal_contacts.csv` | One test contact per portal level |
| `data/webhook-events.json` | 13 events incl. duplicate deliveries, a late older event and an unknown ID |
| `scripts/sync_simulator.py` | Staging → idempotent upsert rules the flows implement |
| `scripts/security_check.py` | What each portal contact should see (compare with the live site) |
| `scripts/make_sample_data.py` | (Re)creates the data |
| `docs/security-matrix.md` | Roles × tables, business units, column security, integration identities |
| `docs/portal-table-permissions.md` | Power Pages parent/child table permissions for four levels |
| `docs/phase-plan.md` | Five phases with acceptance gates |
| `tests/test_truss.py` | 6 tests (duplicates, stale events, unknown IDs, portal scopes) |
| `architecture.*` | Diagram (PNG / SVG / editable DOT) |

## How to use
1. `python scripts/make_sample_data.py`
2. `python scripts/sync_simulator.py` and `python scripts/security_check.py`
3. `python -m pytest tests`
4. Build the Dataverse tables from the CSV headers, add an alternate key on External Reference
   (system + external id), then follow the docs.

Features, preview flags and prices were checked on Microsoft Learn and Microsoft's pricing pages on 2 Dec 2026; re-check them.
