# Day 51 · GUARD – Grant, Users, Apps, Report-only, Devices

A **Conditional Access baseline kept as code** for a growing company on Microsoft 365 Business Premium
(Microsoft Entra ID P1): seven policies as Microsoft Graph JSON, a linter, an offline "who would break?"
simulation over sample sign-ins, a staged rollout plan, and Graph PowerShell scripts to deploy report-only
and ask Entra's What If API. Built for a fictional company on `contoso-guard.example`.

> Everything here is fictional: company, people, guests, domains and sign-ins. The role IDs in
> `data/admin-roles.json` are Microsoft's built-in role template IDs, the same in every tenant.

## What's inside
| Path | What it is |
|---|---|
| `policies/CA000–CA006.json` | The baseline: block legacy auth, MFA for all, phishing-resistant MFA for 14 admin roles, block device code flow, secure security-info registration, MFA for guests, high-risk sign-ins (P2, disabled) |
| `data/personas.csv` | 12 personas incl. 2 break-glass accounts, a Global-Admin-as-daily-account, a copier, a Teams Room, 2 guests |
| `data/signins.csv` | 16 sample sign-ins (apps, client types, device code flow, risk) |
| `data/existing-policies/` | Two "found in the tenant" policies with typical mistakes, for `lint --dir` |
| `data/admin-roles.json` | Built-in admin role template IDs used by CA002 |
| `scripts/guard.py` | `lint`, `simulate`, `plan` |
| `scripts/deploy.ps1` | Backup, resolve group placeholders, create/update, report-only unless `-Enable` |
| `scripts/whatif.ps1` | What If evaluation for one sign-in (`Test-MgIdentityConditionalAccess`) |
| `docs/runbook.md` | Five waves from backup to switched on |
| `out/` | Generated impact report and rollout plan |
| `tests/test_guard.py` | 7 tests |
| `architecture.*` | Diagram (PNG / SVG / editable DOT); `scripts/diagram.py` redraws it |

## How to use
1. `python scripts/guard.py lint --dir data/existing-policies` → 4 BLOCK (no break-glass exclusion, no naming), 4 WARN.
2. `python scripts/guard.py lint` → the new baseline: 0 BLOCK, 3 INFO.
3. `python scripts/guard.py simulate` → 11 sign-in/policy pairs would break → `out/impact-report.md`
4. `python scripts/guard.py plan` → `out/rollout-plan.md`
5. `python -m pytest tests` → 7 passed
6. In a trial tenant (PowerShell 7 + Microsoft.Graph module): create the `GRP-CA-*` groups, then
   `./scripts/deploy.ps1 -BackupOnly`, `./scripts/deploy.ps1`, and later `./scripts/deploy.ps1 -Enable CA002`.

The simulation is a teaching model of a few conditions, not Entra's engine. The PowerShell scripts are untested
samples. Features and licensing were checked on Microsoft Learn on 10 Dec 2026 (Conditional Access needs Entra ID P1,
risk-based policies P2; user actions aren't evaluated in report-only; What If is a v1.0 Graph API).
