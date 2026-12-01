<#
.SYNOPSIS
  ATTIC step 1: export the public folder tree, sizes, mail settings and permissions to CSV.
.NOTES
  Exchange Online PowerShell (ExchangeOnlineManagement V3). Read-only: changes nothing.
  Run as an Exchange administrator. Test in a trial tenant first.
#>
param([string]$OutDir = ".\out")

New-Item -ItemType Directory -Force -Path $OutDir | Out-Null
Connect-ExchangeOnline

$folders = Get-PublicFolder -Recurse -ResultSize Unlimited | Where-Object { $_.Identity -ne "\" }

$rows = foreach ($f in $folders) {
    $s = Get-PublicFolderStatistics -Identity $f.EntryId
    $perm = Get-PublicFolderClientPermission -Identity $f.EntryId
    $custom = $perm | Where-Object { $_.AccessRights -notmatch '^(Owner|PublishingEditor|Editor|Author|Reviewer|None)$' }
    $smtp = ""
    if ($f.MailEnabled) { $smtp = (Get-MailPublicFolder -Identity $f.EntryId).PrimarySmtpAddress }
    [pscustomobject]@{
        FolderPath    = $f.Identity.ToString()
        FolderClass   = $f.FolderClass
        ItemCount     = $s.ItemCount
        SizeMB        = [math]::Round(($s.TotalItemSize.ToString() -replace '.*\(([\d,]+) bytes\).*','$1' -replace ',','') / 1MB, 1)
        MailEnabled   = $f.MailEnabled
        PrimarySmtp   = $smtp
        HasSubfolders = $f.HasSubfolders
        LastModified  = ($s.LastModificationTime).ToString("yyyy-MM-dd")
        UniqueUsers   = ($perm | Where-Object { $_.User.DisplayName -notin 'Default','Anonymous' }).Count
        CustomRoles   = [bool]$custom
    }
}
$rows | Export-Csv "$OutDir\public-folders.csv" -NoTypeInformation -Encoding UTF8

# Permissions in long form (one row per folder + user) for the rebuild
$folders | ForEach-Object {
    $id = $_.Identity.ToString()
    Get-PublicFolderClientPermission -Identity $_.EntryId | ForEach-Object {
        [pscustomobject]@{ FolderPath = $id; User = $_.User.DisplayName; AccessRights = ($_.AccessRights -join ";") }
    }
} | Export-Csv "$OutDir\public-folder-permissions.csv" -NoTypeInformation -Encoding UTF8

Write-Host "Inventory written to $OutDir. Next: python scripts/classify.py"
