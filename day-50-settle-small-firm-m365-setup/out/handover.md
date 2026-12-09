# What was configured – Fabrikam Tax & Advisory (fictional)

**Licence:** Microsoft 365 Business Premium

## Email and domain
- Primary domain for all users: `fabrikam-cpa.example`; old addresses kept as aliases (`fabrikamtax.example`).
- DNS records:
  - `TXT` `@` → `MS=msXXXXXXXX  (verification value from the admin center)`
  - `MX` `@` → `fabrikam-cpa-example.mail.protection.outlook.com  (copy exact value from the admin center)`
  - `CNAME` `autodiscover` → `autodiscover.outlook.com`
  - `TXT` `@` → `v=spf1 include:spf.protection.outlook.com include:mail.example-crm.example -all`
  - `CNAME` `selector1._domainkey` → `copy from Defender portal / Get-DkimSigningConfig (new domains: *.dkim.mail.microsoft)`
  - `CNAME` `selector2._domainkey` → `copy from Defender portal / Get-DkimSigningConfig`
  - `TXT` `_dmarc` → `v=DMARC1; p=none; pct=100; rua=mailto:dmarc-reports@fabrikam-cpa.example`
- DMARC starts at p=none; move to quarantine after 2–4 weeks of clean reports, then reject.

## Sign-in and admin
- Conditional Access: MFA for all users, phishing-resistant MFA for admins, legacy authentication blocked (started in report-only).
- Emergency access: 2 cloud-only accounts, excluded from CA, sign-in alert. Daily Global Admins before: Alex Rivera, Jordan Lee; now narrower roles.

## Devices
- Intune automatic enrollment on; laptops joined to Entra ID from Settings > Accounts > Access work or school (no reset).

## Files
- SharePoint site 'Clients' with folders: Clients A-M, Clients N-Z, Tax returns, Admin (partners only).
- External sharing: Existing guests.

## Phone
- Office line +1 555 010 0199 (port), auto attendant on a resource account, shared voicemail to 'Front desk'.

## Things to know
- OneDrive URLs changed with the new usernames: re-share old OneDrive links.
- Review: emergency account test every 90 days; DMARC reports monthly.
