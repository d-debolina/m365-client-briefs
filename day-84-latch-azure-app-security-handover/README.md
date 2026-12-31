# Day 84 · LATCH – Least-privilege vault, Authenticated mail, Turned-over secrets, Checked releases, Handover

Taking over a small live Azure web app (React + ASP.NET Core, Azure SQL, App Service, GitHub Actions) whose original
developers have left, before a fixed client launch: get releases working again, move Key Vault from access policies
to Azure RBAC, move email from SMTP AUTH with a password to Microsoft Graph `sendMail` with the app's managed identity,
and rotate every password and key. Every change lands on a test copy first and needs written approval before Production.

> All data is fictional (Contoso-style names, `.example` addresses, fake placeholder secrets).

## What's inside
| Path | What it is |
|---|---|
| `data/handover-notes.md` | The (fictional) notes left by the previous developers |
| `data/keyvault-access-policies.json` | Current access policies, including a former developer with full access |
| `data/app-settings.json` | App Service settings export: inline secrets, a pinned Key Vault version, SMTP password |
| `data/secrets-inventory.csv` | Every secret, where it lives and when it was last rotated |
| `scripts/latch.py` | Rules model → `out/rbac-plan.csv`, `out/rotation-plan.csv`, `out/findings.md` |
| `docs/keyvault-rbac-migration.md` | Azure CLI steps: role assignments first, then switch the model |
| `docs/email-graph.md` | RBAC for Applications in Exchange Online (one sender mailbox) + C# `sendMail` with a managed identity |
| `docs/stage-plan.md` | The three paid stages, gates and what's out of scope |
| `tests/test_latch.py` | 6 tests |
| `scripts/make_data.py`, `scripts/diagram.py` | Regenerate the data and the diagram |
| `architecture.*` | Diagram (PNG / SVG / editable DOT) |

## How to use
1. `python scripts/latch.py` → 4 role assignments, 1 principal removed, 4 findings, 6 secrets in rotation order.
2. `python -m pytest tests` → 6 passed.
3. Run the same script against your real (redacted) exports before touching anything live.

Checked on Microsoft Learn on 31 Dec 2026: Azure RBAC is the default for new vaults from control-plane API
`2026-02-01`; only selected preview control-plane versions are being retired; RBAC for Applications replaces
Application Access Policies in Exchange Online. SMTP AUTH Basic auth default-off rollout from late January 2027
(Exchange Team blog, 16 Dec 2026).
