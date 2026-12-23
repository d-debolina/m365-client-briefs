# SENTRY – scope, access and rules of engagement

## Roles (minimum, read-only, removed on an agreed date)
| Where | Role | What it shows |
|---|---|---|
| Each authorised subscription | Reader | Resources, NSGs, storage, Key Vault settings, locks |
| Each authorised subscription | Security Reader | Defender for Cloud recommendations and secure score |
| Recovery Services vaults | Backup Reader | Backup coverage, retention, soft delete, immutability |
| Entra ID | Global Reader | Users, roles, Conditional Access, app consents, Exchange and SharePoint settings |
| Management group | Reader **only if every subscription under it is authorised** | Inherited assignments |

Named guest account, MFA required, no shared credentials. Alternative: screen-share while the client's admin runs the exports.

## Run order (5–6 hours)
1. Exports first (about 1 h): Defender CSV + the 5 KQL files + the Graph/Exchange reads in `scripts/collect-readonly.ps1`.
2. Normalise into the evidence log (`scripts/sentry.py`) (about 1 h).
3. Hand-check the top findings on 1–2 critical subscriptions (about 2 h).
4. Write the brief and the blind-spot list (about 1 h), then one walkthrough call.

## Never
No configuration changes, no penetration testing, no scanning or probing, no third-party tools.
Redacted screenshots only when approved. Delete working copies at hand-off and confirm in writing.
