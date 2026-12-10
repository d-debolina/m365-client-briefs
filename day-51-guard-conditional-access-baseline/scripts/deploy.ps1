<#
.SYNOPSIS
  GUARD: deploy the Conditional Access baseline in policies/ with Microsoft Graph PowerShell.

.DESCRIPTION
  - Always exports the tenant's current policies to out/backup-<timestamp>.json first.
  - Resolves "group:<DisplayName>" placeholders to group object IDs (the groups must exist).
  - Creates a policy if no policy with the same displayName exists, otherwise updates it.
  - Every policy is written as report-only (or disabled, if the file says so) unless its CA number
    is listed in -Enable. Nothing is ever deleted.
  Needs the Conditional Access Administrator (or Security Administrator) role.
  Untested sample: run it in a trial tenant first.

.EXAMPLE
  ./deploy.ps1 -BackupOnly
  ./deploy.ps1                     # all policies report-only / disabled
  ./deploy.ps1 -Enable CA002       # switch CA002 on after its report-only week
#>
param(
  [string]$PolicyFolder = (Join-Path $PSScriptRoot '..' 'policies'),
  [string[]]$Enable = @(),
  [switch]$BackupOnly
)
$ErrorActionPreference = 'Stop'
Import-Module Microsoft.Graph.Identity.SignIns
Connect-MgGraph -Scopes 'Policy.Read.All','Policy.ReadWrite.ConditionalAccess','Group.Read.All' -NoWelcome

$out = Join-Path $PSScriptRoot '..' 'out'
New-Item -ItemType Directory -Force -Path $out | Out-Null
$existing = Get-MgIdentityConditionalAccessPolicy -All
$stamp = Get-Date -Format 'yyyyMMdd-HHmmss'
$existing | ConvertTo-Json -Depth 20 | Set-Content (Join-Path $out "backup-$stamp.json")
Write-Host "Backed up $($existing.Count) policies to out/backup-$stamp.json"
if ($BackupOnly) { return }

function Resolve-Groups([object[]]$items) {
  foreach ($i in $items) {
    if ($i -like 'group:*') {
      $name = $i.Substring(6)
      $g = Get-MgGroup -Filter "displayName eq '$name'" -Top 2
      if ($g.Count -ne 1) { throw "Group '$name' not found (or not unique)" }
      $g.Id
    } else { $i }
  }
}

foreach ($file in Get-ChildItem $PolicyFolder -Filter 'CA*.json' | Sort-Object Name) {
  $p = Get-Content $file.FullName -Raw | ConvertFrom-Json -AsHashtable
  $p.Remove('_guardNote')
  $u = $p.conditions.users
  foreach ($k in 'includeGroups','excludeGroups') { if ($u.ContainsKey($k)) { $u[$k] = @(Resolve-Groups $u[$k]) } }

  $id = $p.displayName.Substring(0,5)
  if ($Enable -contains $id) { $p.state = 'enabled' }
  elseif ($p.state -eq 'enabled') { $p.state = 'enabledForReportingButNotEnforced' }

  $match = $existing | Where-Object DisplayName -eq $p.displayName
  if ($match) {
    Update-MgIdentityConditionalAccessPolicy -ConditionalAccessPolicyId $match.Id -BodyParameter $p
    Write-Host "Updated  $($p.displayName) -> $($p.state)"
  } else {
    New-MgIdentityConditionalAccessPolicy -BodyParameter $p | Out-Null
    Write-Host "Created  $($p.displayName) -> $($p.state)"
  }
}
