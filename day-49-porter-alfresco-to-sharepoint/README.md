# Day 49 · PORTER – Profile, Order, Remap, Transfer, Evidence, Retire

A kit for moving an **Alfresco Content Services** repository to **SharePoint Online** in waves:
a read-only inventory, an assessment that finds the blockers before the transfer does, mapping files for the
content model and permissions, a wave plan, target provisioning with PnP PowerShell, and a validation step
that proves each wave (counts, sizes, versions).

> Everything here is fictional: the Contoso-style sites, people, groups and documents.

## What's inside
| Path | What it is |
|---|---|
| `data/alfresco_inventory.csv` | 1,050 nodes in 4 Alfresco sites, as a REST API v1 / CMIS crawl would give them, with 10 deliberate problems |
| `data/content_model_map.csv` | Alfresco types, aspects and properties → SharePoint content types and columns |
| `data/authority_map.csv` | Alfresco site groups and users → SharePoint groups and Entra UPNs |
| `scripts/porter.py` | `assess` (BLOCK / WARN / SKIP), `plan` (waves), `validate` (source vs target manifest) |
| `scripts/provision.ps1` | PnP.PowerShell: site columns, content type, library versioning, groups (app-only) |
| `scripts/make_sample_data.py` · `scripts/diagram.py` | Recreate the data and the diagram |
| `docs/migration-runbook.md` | Route decision, profile, assess, remap, provision, transfer, evidence, cut-over |
| `out/` | `assessment.csv`, `waves.json`, `target_manifest_finance.csv` (simulated target after wave 3) |
| `tests/test_porter.py` | 6 tests |
| `architecture.*` | Diagram (PNG / SVG / editable DOT) |

## How to use
1. `python scripts/make_sample_data.py`
2. `python scripts/porter.py assess` → 4 BLOCK (invalid characters, path over 400 characters, file over 250 GB, unmapped leaver in an ACL), 36 WARN, 1 SKIP. Exit code 1 while blockers exist.
3. `python scripts/porter.py plan` → 4 waves, simplest first, HR (31 items with unique permissions) last.
4. `python scripts/porter.py validate --site finance` → 3 held back, 1 missing, 1 size mismatch, 1 version mismatch → fail.
5. `python -m pytest tests` → 6 passed

Limits and tool support were checked on Microsoft Learn on 9 Dec 2026 (no Microsoft tool lists Alfresco as a source;
Migration API is GA; 400-character paths; 250 GB files; 500-version tenant default). Re-check before you quote.
