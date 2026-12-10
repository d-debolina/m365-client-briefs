# GUARD runbook: Conditional Access baseline in five waves

| Wave | When | What | Done when |
|---|---|---|---|
| 0 | Start | Two cloud-only emergency access accounts (FIDO2), sign-in alert, `deploy.ps1 -BackupOnly`, review Microsoft-managed and Baseline security mode policies, `guard.py lint` on the existing export | Lint of the new baseline is clean; backup saved |
| 1 | + 1 day | `deploy.ps1` (all report-only / disabled); MFA registration campaign; copier moved off SMTP AUTH basic | Policies visible in Entra, Report-only tab populated |
| 2 | + 1 week | Review report-only results (sign-in logs or the insights workbook); fix everyone in `out/rollout-plan.md` | No unexplained "Failure" results |
| 3 | + 1–2 weeks | Switch on CA002 → CA000 → CA003 → CA001 + CA005 (`deploy.ps1 -Enable ...`), one or two per day | Helpdesk calls back to normal |
| 4 | After pilot | CA004 for GRP-CA-Pilot, then all users; CA006 only if the tenant has Entra ID P2 | Handover signed off |

Rollback: run `deploy.ps1` without `-Enable` for that policy (back to report-only). Never delete; deleted policies stay restorable for 30 days.

Naming standard: `CA<nnn>-<Persona>-<PolicyType>-<Apps>-<Platform>-<Control>`.
