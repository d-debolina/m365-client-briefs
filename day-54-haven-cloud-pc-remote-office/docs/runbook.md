# HAVEN implementation runbook (fictional 5-person office)

Order matters: identity first, then files, then Cloud PCs, then the locks, then proof.
Run every Conditional Access policy in **report-only** for a few days before you switch it on.

## 1. Identity (day 1)
- Microsoft 365 Business Premium for the five named people. Two **emergency access accounts** (no licence needed for sign-in, long passwords, kept in the safe).
- Groups: `GRP-HAVEN-Remote` (3), `GRP-HAVEN-Office` (2), `GRP-HAVEN-BreakGlass` (2).
- HAVEN-CA03 (MFA for everyone) and HAVEN-CA04 (block legacy authentication), both excluding break-glass. See Day 51 GUARD for a fuller baseline.

## 2. Files (days 1-2)
- SharePoint sites: **Clients** (one library per client year or one library with a Client column) and **Admin**; an **Accounting files** library for the accounting app's backups.
- External sharing for these sites: existing guests only (or off). Office PCs sync with OneDrive; remote staff open the same files inside the Cloud PC.
- Sensitivity labels: Public, Internal, Confidential - Clients. DLP policy HAVEN-DLP01 on Exchange, SharePoint and OneDrive.
- Exchange: outbound spam policy, automatic forwarding **Off**.

## 3. Cloud PCs (day 2)
- Turn on **Enroll new Cloud PCs in Microsoft Intune** (Microsoft 365 admin center > Settings > Org settings > Windows 365) *before* assigning Windows 365 Business licences.
- Assign licences: 2vCPU/8GB/128GB for the two accounting-app users, 2vCPU/4GB/128GB for the assistant (`python scripts/haven.py size`).
- Install the accounting and tax apps (Intune Win32 app, or by hand on each Cloud PC for three users). Check each vendor's licence terms for a cloud-hosted Windows desktop.

## 4. Locks (day 3)
- Intune settings catalog policy for the Cloud PC device group: **Do not allow Clipboard / drive / client printer / supported Plug and Play device redirection = Enabled** (blocked). Windows 365 already disables these by default on new Cloud PCs; the policy keeps it that way and documents it.
- Screen capture protection and watermarking (Azure Virtual Desktop administrative template in the settings catalog). Test that your users' Windows App clients still connect.
- HAVEN-CA01 (`config/ca-office365-cloudpc-only.json`): remote staff can reach Office 365 only from a device whose model starts with "Cloud PC". **Exclude the Windows 365 and Azure Virtual Desktop apps** (and Microsoft Remote Desktop if single sign-on is on), or remote staff can't even connect.
- HAVEN-CA02: office staff need a compliant (Intune) device.
- SharePoint admin center > Access control > Unmanaged devices: **Allow limited, web-only access**.

## 5. Backup and proof (day 4)
- Microsoft 365 Backup policies for every site, OneDrive and mailbox; one test restore.
- Cloud PC restore points are on by default for Windows 365 Business (short-term every 12 hours, plus weekly).
- `python scripts/haven.py check` → 0 FAIL. Then run the handover checklist with the owner and keep the screenshots.

## Accounting company files
The brief says simultaneous access isn't needed. Keep each live company file on the Cloud PC of the person working on it, and save the app's own backup file to the **Accounting files** library at the end of each session (a small Power Automate reminder helps). Many accounting vendors advise against opening a live company file from a synced cloud folder; follow your vendor's guidance.
