# Lock the old folders, and make sure the new places are retained and backed up

## Lock (read-only, still searchable)
For every user on a migrated folder, set **Reviewer** (read only) and keep a backup of the old permissions:

```powershell
Get-PublicFolder "\Intake\Info" -Recurse | ForEach-Object {
  $id = $_.EntryId
  Get-PublicFolderClientPermission $id | Export-Csv .\out\perm-backup.csv -Append -NoTypeInformation
  Get-PublicFolderClientPermission $id | Where-Object { $_.User.DisplayName -notin 'Default','Anonymous' } |
    ForEach-Object { Set-PublicFolderClientPermission -Identity $id -User $_.User -AccessRights Reviewer }
  Set-PublicFolderClientPermission -Identity $id -User Default -AccessRights None
}
```
Folders that moved to Microsoft 365 Groups: use Microsoft's `LockAndSavePublicFolderProperties.ps1` instead.

## Retention and backup checklist per new location
| Location | Check |
|---|---|
| Shared mailbox | In the Purview retention policy scope? Archive / litigation hold needs **Exchange Online Plan 2** (or Plan 1 + Exchange Online Archiving). Over 50 GB needs a licence too. |
| Microsoft 365 Group | Group mailbox and its SharePoint site both in scope of the retention policy? |
| SharePoint library | Site in scope; retention label on the library if records rules apply |
| Third-party archive / backup | New mailboxes added to capture (journaling or API). Is the tool itself free of EWS? |

Tip: list every new mailbox and group in one sheet with a "covered by" column. Gaps are usually the intake mailboxes.
