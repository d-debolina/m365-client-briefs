# Day 70 · SENTRY – Scope, Export, Normalise, Triage, Rank, Yield

A **read-only security configuration review** of an Azure environment (several subscriptions) and its Microsoft 365
tenant, done in about 5–6 hours. Export Microsoft's own results first (Defender for Cloud, Azure Resource Graph,
Microsoft Graph), hand-check the top items, and hand over an **evidence log** where every row says how it is known:
verified, client-supplied, sampled or not verified. Not a penetration test: nothing installed, nothing changed.

> Everything here is fictional: the tenant (`Fabrikam`), people, subscriptions, IPs (documentation range) and findings.

## What's inside
| Path | What it is |
|---|---|
| `data/*.csv`, `data/*.json` | Fictional exports: Defender recommendations, ARG role assignments / NSGs / storage / Key Vault-backup-locks, Entra users, Conditional Access, Microsoft 365 settings, client-supplied evidence |
| `queries/01–05*.kql` | Azure Resource Graph queries: role assignments, open management ports, storage settings, Defender recommendations, Key Vault + locks |
| `scripts/collect-readonly.ps1` | Read-only collection with Az.ResourceGraph, Microsoft Graph PowerShell and Exchange Online (untested sample) |
| `scripts/sentry.py` | Rules → `out/evidence-log.csv`, `out/technical-brief.md`, `out/blind-spots.md` |
| `docs/scope-and-access.md` | Minimum roles, time box, rules of engagement |
| `tests/test_sentry.py` | 6 tests |
| `architecture.*` | Diagram (PNG / SVG / editable DOT); `scripts/diagram.py` redraws it |

## How to use
1. `python scripts/sentry.py` → 19 findings · Critical 3 · High 11 · Medium 4 · Low 1.
2. Open `out/evidence-log.csv` in Excel and filter on `status` to see what was verified vs client-supplied.
3. `python -m pytest tests` → 6 passed.
4. In your own trial subscription and tenant, give a test guest Reader + Security Reader + Global Reader, run
   `scripts/collect-readonly.ps1`, and compare.

Checked on Microsoft Learn on 23 Dec 2026: Global Reader can't run `Get-InboxRule` or see Secure Score in the Defender
portal, and the OneDrive admin centre doesn't support it; `signInActivity` needs Entra ID P1/P2 and `AuditLog.Read.All`;
Defender for Cloud recommendations CSV is capped at 25,000 rows (it's Resource Graph underneath); inherited role
assignments need `authorizationScopeFilter` (API 2021-06-01-preview or later). The rules in `sentry.py` are a teaching
model, not Defender for Cloud's engine.
