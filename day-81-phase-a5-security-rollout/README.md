# Day 81 · PHASE – Protect identities, Harden devices, Arm the defenders, Seal the data, Evidence & handover

A **gated rollout plan for a Microsoft 365 A5 (or E5) security and compliance implementation**: Entra ID, MFA,
Conditional Access and PIM; Intune for about 750 Windows and macOS devices; Defender for Endpoint, Defender for
Office 365 and Defender XDR; Purview labels, DLP, Insider Risk and eDiscovery; SharePoint/OneDrive/Teams sharing;
Microsoft 365 Backup with timed restore tests; then handover. A **6-week essential track** and a **12-week full plan**,
with a small checker that proves the plan's order makes sense.

> Everything here is fictional: the tenant (`Fabrikam Learning Group`), people, devices, sites and sizes.

## What's inside
| Path | What it is |
|---|---|
| `data/plan.csv` | 27 tasks: workstream, start week, length, dependencies, essential (Y/N), gate |
| `data/devices.csv` | 750 fictional devices (610 Windows, 140 macOS): ownership, OS, zero-touch registration, pilot flag |
| `data/conditional-access.json` | Six baseline policies, all starting in report-only with break-glass excluded |
| `data/labels.json`, `data/dlp-stages.json` | Secure-by-default label taxonomy and staged DLP (simulation → tips → block) |
| `data/backup-scope.csv`, `data/restore-tests.csv` | What goes into Microsoft 365 Backup, and the restore test log |
| `scripts/make_data.py` | Regenerates the data (seeded) |
| `scripts/phase.py` | Checks the plan → `out/plan-check.md`, `out/wave-plan.csv`, `out/backup-estimate.md` |
| `docs/gates.md` | Go / no-go gates G0–G5 with the evidence each one needs |
| `tests/test_phase.py` | 6 tests |
| `architecture.*` | Diagram (PNG / SVG / editable DOT); `scripts/diagram.py` redraws it |

## How to use
1. `python scripts/phase.py` → essential track ends week 6 · full plan ends week 12 · 0 problems · 683 corporate
   devices in 7 waves · backup about $1,008/month for everything in scope ($317 for critical only).
2. Move a task in `data/plan.csv` (for example start `I03` in week 2) and run it again to see the checker complain.
3. `python -m pytest tests` → 6 passed.

Checked on Microsoft Learn on 29 Dec 2026: Microsoft 365 Backup is pay-as-you-go at $0.15/GiB/month (live size plus
second-stage recycle bin / deleted items; restores free) and Entra Backup and Recovery Premium is in preview; PIM
needs Entra ID P2 or ID Governance for every eligible user and approver; Microsoft-managed Conditional Access policies
appear in report-only and are switched on by Microsoft after at least 30 days unless you act; classic eDiscovery was
retired on 31 Aug 2025 (use the new experience); Purview's "secure by default" deployment model starts with default
labels and DLP. The rules in `phase.py` are a teaching model, not a Microsoft tool.
