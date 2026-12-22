<#
 TUNNEL - create the compliance and Conditional Access policies from the JSON files (report-only).
 Untested sample for a trial tenant. PowerShell 7 + Microsoft.Graph module.
   ./deploy.ps1                      # create/update CA101-103 as report-only
   ./deploy.ps1 -Enable CA101        # switch one policy On
   ./deploy.ps1 -ReportOnly CA101    # rollback
#>
param([string]$Enable, [string]$ReportOnly)
Connect-MgGraph -Scopes "Policy.ReadWrite.ConditionalAccess","Policy.Read.All","Group.Read.All","DeviceManagementConfiguration.ReadWrite.All"
$groups = @{}
foreach ($g in "GRP-CA-TUNNEL-SCOPE","GRP-CA-BREAKGLASS","GRP-CA-EXCLUDE-SHARED") {
  $groups[$g] = (Get-MgGroup -Filter "displayName eq '$g'").Id
  if (-not $groups[$g]) { throw "Group $g not found - create it first" }
}
Get-ChildItem "$PSScriptRoot/../policies/CA*.json" | ForEach-Object {
  $json = Get-Content $_ -Raw
  foreach ($k in $groups.Keys) { $json = $json.Replace("{{$k}}", $groups[$k]) }
  $body = $json | ConvertFrom-Json -AsHashtable
  $id = $_.BaseName
  if ($Enable -eq $id) { $body.state = "enabled" }
  elseif ($ReportOnly -eq $id) { $body.state = "enabledForReportingButNotEnforced" }
  $existing = Get-MgIdentityConditionalAccessPolicy -Filter "startswith(displayName,'$id ')"
  if ($existing) { Update-MgIdentityConditionalAccessPolicy -ConditionalAccessPolicyId $existing.Id -BodyParameter $body; "updated $id -> $($body.state)" }
  else { New-MgIdentityConditionalAccessPolicy -BodyParameter $body | Out-Null; "created $id -> $($body.state)" }
}
