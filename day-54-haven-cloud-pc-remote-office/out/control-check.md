# HAVEN control check - `controls.json`

**0 FAIL · 0 WARN · 18 PASS**

| Requirement | Result | Detail |
|---|---|---|
| R1 Secure access: MFA for everyone | PASS | HAVEN-CA03 on |
| R1 Secure access: legacy authentication blocked | PASS | HAVEN-CA04 on |
| R2 Central files live in SharePoint, not on a Cloud PC disk | PASS | files_location = SharePoint |
| R3 Office staff are not forced onto Cloud PCs | PASS | CA01 targets the remote group only |
| R3 Office PCs must be compliant (Intune) | PASS | HAVEN-CA02 on |
| R4 No copy-out: clipboard, drive, printer and USB redirection blocked | PASS | all blocked |
| R4 No copy-out: screen capture protection + watermark | PASS | both on |
| R4 CA01 doesn't lock remote staff out of their own Cloud PC | PASS | Windows 365 + AVD excluded |
| R4 CA01 exempts Cloud PCs with a device filter | PASS | device.model -startsWith "Cloud PC" |
| R4 SharePoint: unmanaged devices get web-only access or none | PASS | AllowLimitedAccess |
| R4 External sharing is not 'Anyone' / new guests | PASS | ExistingExternalUserSharingOnly |
| R4 Automatic forwarding to personal mailboxes is off | PASS | outbound spam policy auto-forwarding = Off |
| R4 DLP covers Exchange, SharePoint and OneDrive | PASS | covered |
| R4 A 'Confidential - Clients' sensitivity label exists | PASS | Public, Internal, Confidential - Clients |
| R5 Accounting app users get at least 8 GB RAM | PASS | ok |
| R6 Emergency access accounts excluded from every CA policy | PASS | ok |
| R6 Cloud PCs enrolled in Intune (so policies apply) | PASS | True |
| R6 Microsoft 365 Backup on (version history isn't a backup) | PASS | True |
