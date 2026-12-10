# GUARD rollout plan

## Wave 0: before any policy (day 1)
- Two cloud-only emergency access accounts with FIDO2 keys in GRP-CA-Exclude-BreakGlass; sign-in alert.
- Export existing policies (`deploy.ps1 -BackupOnly`).
- Check the Microsoft-managed and Baseline security mode policies already in the tenant.
- Lint must be clean: 0 BLOCK issue(s) right now.

## Wave 1: report-only (at least 1 week)
- Deploy CA000, CA001, CA002, CA003, CA005 as report-only. Review the Report-only tab in sign-in logs.
- Fix the people below before switching anything on:

  - auditor@northwind.example: NEEDS MFA (no method registered)
  - finance.mgr@contoso-guard.example: BLOCK
  - it.lead@contoso-guard.example: NEEDS Phishing-resistant MFA (has only authenticator)
  - new.starter@contoso-guard.example: NEEDS MFA (no method registered)
  - room.boardroom@contoso-guard.example: NEEDS MFA (no method registered)
  - sales.rep@contoso-guard.example: BLOCK
  - scanner@contoso-guard.example: BLOCK
  - scanner@contoso-guard.example: NEEDS MFA (no method registered)

## Wave 2: switch on, smallest blast radius first
1. CA002 admins (after every admin has a FIDO2 key or Windows Hello)
2. CA000 legacy auth (after the copier uses a supported method and the temp group is empty)
3. CA003 device code flow (Teams Rooms excluded via their group)
4. CA001 all users + CA005 guests (after an MFA registration campaign)
5. CA004 security info registration: pilot group first, because user actions can't run in report-only

## Rollback
- Set the policy back to report-only; never delete. Deleted policies can be restored for 30 days.
