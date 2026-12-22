# TUNNEL runbook (pilot → wave 2)

0. **Safety first.** Create two cloud-only break-glass accounts, exclude them (group `GRP-CA-BREAKGLASS`) from every policy, test sign-in, store credentials offline.
1. **Fix the profiles** in `out/profile-audit.md`: assign the macOS compliance policy, finish the Android one, fix FileVault escrow, remove the 2023 restriction that conflicts, deploy the Enterprise SSO plug-in and the Defender app.
2. **Compliance policies** (`policies/COMP-*.json`) assigned to all devices. Set *Mark devices with no compliance policy assigned as* → **Not compliant** only after step 1.
3. **Hosted servers:** Ubuntu 24.04 VM with Docker → run the Microsoft Tunnel readiness tool → install Tunnel Gateway (public TLS cert, ≤398 days for iOS) → open TCP/UDP 443. strongSwan IKEv2 on a second small VM for macOS and Windows. Firewall: VPN subnets may reach `fs01:445`, `erp01:443`, `print01:631` only; nothing reaches `db01` directly.
4. **Intune VPN profiles:** iOS/Android → Microsoft Tunnel site, per-app (Outlook stays outside, file and ERP apps inside) or always-on; macOS/Windows → IKEv2 + certificate profile + trusted root, same groups.
5. **CA101/102/103** created report-only (`scripts/deploy.ps1`). Run `python scripts/tunnel.py lockout` with a fresh device export; fix every name on the list.
6. **Waves:** add `GRP-PILOT` → 3 working days report-only → On. Then `GRP-WAVE1`, `GRP-WAVE2`.
7. **Rollback:** CA101 back to report-only. VPN profiles can be unassigned without touching mail access.
8. **Handover:** this runbook, the reports in `out/`, the firewall rule list and the break-glass test date.
