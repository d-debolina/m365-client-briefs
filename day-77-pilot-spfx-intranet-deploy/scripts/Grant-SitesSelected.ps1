<#
  PILOT · give an Azure Function's managed identity write access to exactly two SharePoint sites.
  Step 1 (once): give the managed identity the Microsoft Graph app role Sites.Selected.
  Step 2 (per site): grant the site permission. The identity running step 2 needs Sites.FullControl.All
  (keep that admin app separate from the Function). Run in the TEST tenant first. Placeholders only.
  Requires: Microsoft.Graph PowerShell SDK, PnP.PowerShell 3.x on PowerShell 7.4+ and your own Entra app
  for PnP (Register-PnPEntraIDAppForInteractiveLogin).
#>
param(
  [Parameter(Mandatory)] [string] $ManagedIdentityObjectId,   # Enterprise application object ID of the Function's identity
  [Parameter(Mandatory)] [string] $ManagedIdentityAppId,      # its application (client) ID
  [string[]] $Sites = @("https://contoso.sharepoint.com/sites/cpg-loans",
                        "https://contoso.sharepoint.com/sites/cpg-contracts"),
  [string] $PnPClientId = "<your-PnP-app-client-id>",
  [switch] $WhatIf
)

# --- Step 1: Sites.Selected app role on Microsoft Graph -----------------------------------------
Connect-MgGraph -Scopes "AppRoleAssignment.ReadWrite.All","Application.Read.All"
$graph = Get-MgServicePrincipal -Filter "appId eq '00000003-0000-0000-c000-000000000000'"
$role  = $graph.AppRoles | Where-Object { $_.Value -eq "Sites.Selected" -and $_.AllowedMemberTypes -contains "Application" }
if ($WhatIf) { Write-Host "WhatIf: would assign Sites.Selected ($($role.Id)) to $ManagedIdentityObjectId" }
else { New-MgServicePrincipalAppRoleAssignment -ServicePrincipalId $ManagedIdentityObjectId `
         -PrincipalId $ManagedIdentityObjectId -ResourceId $graph.Id -AppRoleId $role.Id }

# --- Step 2: per-site grant (nothing works until this is done) ----------------------------------
foreach ($site in $Sites) {
  Connect-PnPOnline -Url $site -Interactive -ClientId $PnPClientId
  if ($WhatIf) { Write-Host "WhatIf: would grant write on $site to $ManagedIdentityAppId"; continue }
  Grant-PnPAzureADAppSitePermission -AppId $ManagedIdentityAppId -DisplayName "func-recordfolders" -Permissions Write -Site $site
  Get-PnPAzureADAppSitePermission -Site $site | Format-Table Id, Roles, Apps   # read-back for the evidence log
}
