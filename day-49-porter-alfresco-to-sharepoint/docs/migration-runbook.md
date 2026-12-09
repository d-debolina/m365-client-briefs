# PORTER migration runbook (Alfresco Content Services → SharePoint Online)

Fictional organisation, fictional data. Facts checked on Microsoft Learn on 9 Dec 2026.

## 0. Decisions before anything moves
- **Route.** Microsoft's own tools (SPMT, Migration Manager) do not list Alfresco as a source.
  Options: (a) SharePoint **Migration API** (`CreateMigrationJob`) with your own packages, `SourceType="Other"`;
  (b) a third-party migration tool that reads Alfresco (e.g. ShareGate or similar; check its Alfresco support);
  (c) export to a file share and use SPMT/Migration Manager (fast, but most metadata and permissions are lost and
  everything lands as the default Document content type). PORTER assumes (a) or (b).
- **Versions.** The tenant default is still 500 major versions (manual). Imported versions count toward the limit.
  Decide per library: keep the last 500, raise the limit, or archive full history elsewhere.
- **Leavers.** Authors without an Entra account become "System Account" unless you map them.
- **Read-only.** Agree the cut-over window when Alfresco goes read-only.

## 1. Profile (read-only)
Crawl with a read-only service account through the Alfresco public REST API v1
(`/alfresco/api/-default-/public/alfresco/versions/1/nodes/{id}/children?include=aspectNames,properties,path`
and `/nodes/{id}/versions`) or CMIS 1.1 browser binding. Write one row per node: see `data/alfresco_inventory.csv`.

## 2. Assess and order
`python scripts/porter.py assess` → `out/assessment.csv` (BLOCK / WARN / SKIP).
`python scripts/porter.py plan` → `out/waves.json`. Simplest site first; sites with unique permissions last.

## 3. Remap
- `data/content_model_map.csv`: Alfresco types → content types; aspects/properties → site columns or managed metadata.
- `data/authority_map.csv`: Alfresco groups and site roles → SharePoint groups; users → Entra UPNs.
- Flatten folders that only carried metadata (e.g. year/cost centre folders) into columns.

## 4. Provision the target
`scripts/provision.ps1` (PnP.PowerShell, app-only): site columns, content types, library versioning, groups.
Keep the target site unannounced to users until the wave is validated.

## 5. Transfer (per wave)
1. Pilot: 50 files incl. one of each problem type.
2. Bulk pass with app-only auth, off-peak (nights/weekends in the tenant region), parallel jobs on different sites.
3. Migration API: packages ≈ 250 items / 250 MB, SharePoint-provided encrypted containers, honour `Retry-After`.
4. Delta passes until cut-over; don't rename or move migrated files in the target before the final pass.

## 6. Evidence
`python scripts/porter.py validate --site <site> --target <exported target manifest>`:
expected vs target counts, held-back items, size and version mismatches. Plus permission spot checks (5 per group).

## 7. Cut-over and retire
Source read-only → final delta → validate → open the site → banner in Alfresco pointing to SharePoint →
keep Alfresco read-only for the agreed period → export audit evidence → decommission.
