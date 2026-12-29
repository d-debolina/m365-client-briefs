# PHASE go / no-go gates

Every gate is a short meeting with the client's IT lead. No gate passes on "it looks fine": each one has evidence.

| Gate | Week | Passes when | Evidence |
|---|---|---|---|
| G0 Foundation | 1 | Two break-glass accounts work and are excluded from every policy; rollback plan and comms agreed; pilot group named | Sign-in test of each break-glass account, screenshot of exclusions |
| G1 Identity | 4 | MFA registration above the agreed threshold; Conditional Access baseline reviewed in report-only for 7+ days; standing Global Admins moved to PIM eligible | Registration report, report-only sign-in log export, PIM assignments export |
| G2 Devices & EDR | 5 | Pilot devices compliant; Windows waves enrolled; Defender for Endpoint shows the devices as onboarded | Intune compliance report, Defender device inventory export |
| G3 Collaboration & backup | 6 | Sharing defaults set; backup policies active; three restore tests timed and passed | `data/restore-tests.csv` filled in |
| G4 Data protection | 10 | Labels published; DLP moved from simulation to tips/block on the agreed policies; Insider Risk policy running with pseudonymisation on | Activity explorer / DLP alerts, policy list |
| G5 Handover | 6 or 12 | As-built doc, admin training done, support model signed | Training attendance, runbook links |

Rules of thumb:
- Nothing goes from report-only or simulation to enforced on a Friday.
- One change window per workload per week.
- If a gate fails, the next workstream that depends on it waits. Everything else carries on.
