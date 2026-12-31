# Day 85 · CROWN – Claim the tenant, Recovery accounts, Own the billing, Wind down the leaver, Name the roles

A small business's only Microsoft 365 administrator has left. The owner wants to replace them, get Global
Administrator, create a new mailbox and update user details. CROWN does it in an order that can never lock the
company out: two break-glass accounts and a separate admin account first, the leaver's roles last.

> All data is fictional (Fabrikam-style names, `.example` and invented `onmicrosoft.com` addresses).

## What's inside
| Path | What it is |
|---|---|
| `data/users.csv`, `data/role-assignments.csv` | A 7-account tenant: a leaver who is Global + Billing admin, a shared setup account, no break-glass |
| `data/requests.md` | What the owner asked for |
| `scripts/crown.py` | Rules model → `out/findings.md`, `out/target-roles.csv`, `out/takeover-plan.md` |
| `docs/runbook.md` | Read-only Graph PowerShell checks, break-glass rules, leaver and billing steps |
| `tests/test_crown.py` | 6 tests (including a lock-out guard) |
| `scripts/make_data.py`, `scripts/diagram.py` | Regenerate the data and the diagram |
| `architecture.*` | Diagram (PNG / SVG / editable DOT) |

## How to use
1. `python scripts/crown.py` → 6 findings, a target of 3 Global Administrators (2 break-glass + 1 named), 8 ordered steps.
2. `python -m pytest tests` → 6 passed.

Checked on Microsoft Learn on 31 Dec 2026: fewer than five Global Administrators; two cloud-only emergency access
accounts; mandatory MFA for admin portals also applies to break-glass accounts (passkeys recommended); PIM needs
Entra ID P2 or ID Governance.
