# Day 77 · PILOT – Preview, Install, Least-privilege, Observe, Test

Deploying a **finished** SharePoint Online intranet package the safe way: PnP.PowerShell scripts rehearsed in a
test tenant first, then two pilot sites in production; an SPFx web part whose API permissions a Global Admin approves;
two Azure Function apps with managed identity, Key Vault references and Microsoft Graph `Sites.Selected` limited to
exactly two sites; Purview retention labels (including an event-based one); and a file migration that is reconciled
before cutover. A small gate script checks the evidence after every step.

> All data is fictional (Contoso Property Group, `.example` accounts). No real tenants, people or IDs.

## What's inside
| Path | What it is |
|---|---|
| `data/run-log.csv` | Every script run in test and prod (WhatIf / Live, date, go-ahead ref) – one live run has no WhatIf on purpose |
| `data/site-grants.csv`, `data/approved-sites.csv` | Sites.Selected grants per Function vs what was approved (one extra grant on purpose) |
| `data/migration-source.csv`, `data/migration-target.csv` | 120 files before and after migration (4 broken: missing, versions lost, author overwritten, label lost) |
| `data/agent-clearances.csv` | Agent access requests with approver and expiry (one unapproved, one expired) |
| `scripts/pilot.py` | Six go / no-go gates → `out/gate-report.md` (exit code 1 if any gate fails) |
| `scripts/Grant-SitesSelected.ps1` | Managed identity → Graph `Sites.Selected` → per-site grant on two sites, with `-WhatIf` |
| `docs/deploy-checklist.md` | The 10 steps with the role each needs and the evidence to keep |
| `tests/test_pilot.py` | 6 tests |
| `scripts/make_data.py`, `scripts/diagram.py` | Regenerate the data and the diagram |
| `architecture.*` | Diagram (PNG / SVG / editable DOT) |

## How to use
1. `python scripts/pilot.py` → 2 gates pass, 4 fail with 8 issues to fix (read `out/gate-report.md`).
2. `python -m pytest tests` → 6 passed.
3. In your own test tenant: run `Grant-SitesSelected.ps1 -WhatIf`, then live, and paste the read-back into your log.

Checked on Microsoft Learn on 27 Dec 2026: SPFx 1.24.x is current (Node 22.14+/24/26, Heft toolchain; gulp unsupported
from 1.24), 1.21.1 + Node 22 is still a valid pair; SPFx API requests are approved on the API access page by a Global
Admin (Graph) and are tenant-wide; PnP.PowerShell needs PowerShell 7.4+ and your own Entra app and is community-supported;
`Sites.Selected` gives no access until each site is granted, and the granting identity needs `Sites.FullControl.All`;
PowerShell runs on Flex Consumption but managed dependencies (`requirements.psd1`) don't; event-based retention and
record labels need E5 / Purview Suite.
