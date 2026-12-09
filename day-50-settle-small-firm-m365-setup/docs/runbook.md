# SETTLE runbook – small-firm Microsoft 365 setup (about 12 hours)

Fictional firm and domains. Facts checked on Microsoft Learn on 9 Dec 2026.

## 0. Pre-flight (before hour 1)
`python scripts/settle.py preflight` and clear every BLOCK:
- Licence: Conditional Access needs Entra ID P1 and Intune needs Intune Plan 1 → **Business Premium** (or add-ons).
  On Business Standard only: use **security defaults**, no CA, no Intune.
- Two emergency access accounts (cloud-only, `*.onmicrosoft.com`, passkey/FIDO2), excluded from CA, sign-in alert.
- DNS host access; one SPF record only.
- Porting: carrier account details and billing number that match exactly; Canada needs at least 10 days.
- Laptops: Windows 11, a known local admin, local files backed up (the user gets a new profile after the Entra join).

## 1. Switch the domain (out of hours)
1. Add and verify the new domain (TXT), then add MX, autodiscover and SPF.
2. Users → select all → **Change domains** (username = UPN = primary email).
3. Check every mailbox keeps the old address as an alias: `scripts/check-mail.ps1`.
4. Warn users: OneDrive URLs change, shared OneDrive links break; sign out/in of Office; reopen OneNote.
"Set as default" only affects new accounts.

## 2. Email authentication
SPF `v=spf1 include:spf.protection.outlook.com -all` (+ other senders) → DKIM CNAMEs (copy from the Defender portal
or `Get-DkimSigningConfig`; new domains use `*.dkim.mail.microsoft` targets) → enable DKIM → DMARC `p=none` with `rua`
→ quarantine after clean reports → reject.

## 3. Sign-in and admin
CA templates in **report-only**: MFA for all users, phishing-resistant MFA for admins, block legacy authentication.
Review sign-in logs, then turn On. Replace daily Global Admin use with narrower roles.
SharePoint/OneDrive sharing: org level "Existing guests"; site can be stricter, never looser.

## 4. Laptops into Intune (no reset)
Turn on automatic enrollment (MDM user scope). On each laptop over a Teams call:
Settings → Accounts → Access work or school → Connect → **Join this device to Microsoft Entra ID**.
Assign compliance (BitLocker, OS version) and a security baseline. Autopilot would need a reset; optional later.

## 5. SharePoint site
Team site "Clients", folders from `data/tenant.json`, partners-only folder with unique permissions.

## 6. Office line in Teams
Teams Phone + Calling Plan for the person who answers the line. Resource account (free Teams Phone Resource Account
licence) → auto attendant (hours, menu, after-hours) → shared voicemail to a Microsoft 365 group
(allow external senders to email the group). Port order in Teams admin center → Voice → Phone numbers
(the US & Canada port wizard is labelled preview) or get a new number.

## 7. Test and hand over
`python scripts/settle.py checklist` → `out/test-checklist.md`; `python scripts/settle.py handover` → `out/handover.md`.
