# PILOT deployment checklist (test tenant → two pilot sites)

Every live step: run the script with `-WhatIf`, save the output, get a written go-ahead (prod), run live, run `-Verify`,
log it in `run-log.csv`, then run `python scripts/pilot.py`. Nothing is deleted. Rollback is a script, not a memory.

| # | Step | Who / role | Evidence |
|---|---|---|---|
| 1 | Entra groups and service accounts | Groups Administrator | group IDs (blurred) in the as-built note |
| 2 | Hub + entity sites, libraries, columns, views, permissions (PnP scripts 01–06) | SharePoint Administrator (time-limited) | `-Verify` read-back |
| 3 | Pilot lists from the import workbook; record folders by script only | SharePoint Administrator | row counts vs workbook |
| 4 | Upload `.sppkg` to the tenant app catalog | SharePoint Administrator | app catalog screenshot |
| 5 | Approve the web part's API permission requests (API access page) | **Global Administrator** for Microsoft Graph; Application Administrator for your own APIs | approval screenshot; note: grants are tenant-wide and stay after the app is removed |
| 6 | Function apps: system-assigned identity, Key Vault references (`@Microsoft.KeyVault(...)`), Key Vault Secrets User role | Azure contributor on the resource group | identity + role assignment |
| 7 | Graph `Sites.Selected` for the identity, then a per-site grant on the two sites only (`Grant-SitesSelected.ps1`) | Admin app with `Sites.FullControl.All` (separate, not the Function) | `Get-PnPAzureADAppSitePermission` read-back |
| 8 | Purview: sharing limits, retention labels (executed record, event-based review label), publish to the restricted library | Compliance Administrator | label policy + `ComplianceAssetId` set on items |
| 9 | Migrate: Inventory → Preview → Copy → Reconcile → Cutover (rollback available) | Migration account | `out/gate-report.md` reconcile = PASS |
| 10 | Live acceptance tests, as-built note | Engineer + client | test evidence per test |

Licence check before step 8: event-based retention and "mark items as a record" need Microsoft 365 E5, the
Microsoft Purview Suite add-on (formerly E5 Compliance) or E5 Information Protection & Governance. E3 / Business Premium
cover standard retention labels that people apply manually.
