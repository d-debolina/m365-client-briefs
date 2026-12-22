# Day 68 · TUNNEL – Tidy profiles, Uniform compliance, Network to the servers, No lock-outs, Enrol everyone, Leave a runbook

Microsoft 365 only from **compliant, Intune-managed devices**, plus a **VPN from every managed device** (iPhone, iPad,
Android, Mac, Windows) to servers on a private network at a hosting provider. Microsoft Tunnel for mobile, IKEv2 for
desktops, Conditional Access rolled out report-only first with break-glass accounts and a lock-out simulation.

> Everything here is fictional: company (`Contoso Field Services`), people, devices, IP ranges and servers.

## What's inside
| Path | What it is |
|---|---|
| `data/devices.csv` | 20 devices: iOS, iPadOS (incl. a userless shared iPad), macOS, Android (fully managed, work profile, dedicated, Android 10), Windows 10/11 |
| `data/users.csv` | Users, roles, 2 break-glass accounts |
| `data/intune-profiles.csv` | An export of existing profiles with typical gaps (unassigned, incomplete, conflicting, missing) |
| `data/hosted-servers.csv` | The servers to reach and who needs which port |
| `policies/COMP-*.json` | Compliance policies per platform (Graph shape) |
| `policies/CA101–CA103.json` | Require compliant device · block unknown platforms · shared devices — all report-only, break-glass excluded |
| `scripts/tunnel.py` | `audit`, `readiness`, `lockout`, `plan` |
| `scripts/deploy.ps1` | Create/update the CA policies with Microsoft Graph PowerShell (untested sample) |
| `docs/vpn-decision.md` | Microsoft Tunnel + IKEv2 vs Entra Private Access vs third-party VPN |
| `docs/runbook.md` | Pilot → wave 1 → wave 2, rollback, handover |
| `out/` | Generated reports |
| `tests/test_tunnel.py` | 7 tests |
| `architecture.*` | Diagram (PNG / SVG / editable DOT); `scripts/diagram.py` redraws it |

## How to use
1. `python scripts/tunnel.py all` → 7 profiles need work · 9/20 devices ready · 6 users would lose all Microsoft 365 access if CA101 were switched on today.
2. Read `out/lockout-report.md` and `out/rollout-plan.md` (the pilot group is NO-GO until one iPhone is fixed).
3. `python -m pytest tests` → 7 passed.
4. In a trial tenant: create `GRP-CA-TUNNEL-SCOPE`, `GRP-CA-BREAKGLASS`, `GRP-CA-EXCLUDE-SHARED`, then `./scripts/deploy.ps1`.

The scripts are a teaching model, not Intune's or Entra's engine. Features checked on Microsoft Learn on 22 Dec 2026:
Microsoft Tunnel supports only iOS/iPadOS and Android Enterprise (not dedicated devices; Android 10 support ended
31 Mar 2026), runs in Docker/Podman on Linux and needs Intune Plan 1; iOS per-app VPN isn't supported for IKEv2;
Tunnel and Global Secure Access can't run on the same device; Apple devices need the Enterprise SSO plug-in for
device-based Conditional Access in Safari and non-MSAL apps.
