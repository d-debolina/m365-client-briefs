# Day 38 · ATTIC – Audit, Target, Transfer, Inherit, Close

A practical kit for leaving **Exchange Online public folders** before EWS is switched off: inventory the tree,
decide where every folder goes (shared mailbox, Microsoft 365 Group, SharePoint or archive), move the intake
addresses without changing them, replace an EWS calendar feed with Microsoft Graph, then lock the old folders
and check retention. Built for a fictional investment firm (**Contoso Capital**).

> All firms, funds, clients, addresses and numbers here are fictional. Use a trial tenant.

## What's inside
| Path | What it is |
|---|---|
| `data/public-folders.csv` | A fictional 32-folder tree in the shape the inventory script exports |
| `scripts/Get-PublicFolderInventory.ps1` | Read-only inventory: tree, sizes, mail settings, permissions → CSV |
| `scripts/classify.py` | Decision rules → `out/decision-matrix.csv` + `out/summary.md` |
| `scripts/make_sample_data.py` | (Re)creates the fictional tree |
| `tests/test_attic.py` | 5 tests, incl. "every SMTP address lands on a shared mailbox" |
| `docs/address-cutover-runbook.md` | Move info@ from a public folder to a shared mailbox, with rollback |
| `docs/ews-calendar-to-graph.md` | Find an EWS dependency and replace it with Graph scoped to one mailbox |
| `docs/lock-and-retention.md` | Read-only lock with permission backup + retention/backup checklist |
| `architecture.*` | Diagram (PNG / SVG / editable DOT) |

## How to use
1. `python scripts/make_sample_data.py` then `python scripts/classify.py`
2. `python -m pytest tests`
3. In a real tenant, run `Get-PublicFolderInventory.ps1` and feed its CSV to `classify.py`.
4. Dates, limits and prices were checked on Microsoft Learn and Microsoft's pricing pages on 1 Dec 2026; re-check them.
