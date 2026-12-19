<#
.SYNOPSIS
  One-off: grant the Automation account's managed identity what the two GUEST runbooks need. SAMPLE, UNTESTED.
  Run interactively as an admin who can grant app roles (Privileged Role Administrator or Global Administrator).
#>
param([Parameter(Mandatory)][string]$ManagedIdentityObjectId)

Connect-MgGraph -Scopes 'AppRoleAssignment.ReadWrite.All','Application.Read.All','RoleManagement.ReadWrite.Directory'

function Grant-AppRole($ResourceAppId, [string[]]$Roles) {
  $sp = Get-MgServicePrincipal -Filter "appId eq '$ResourceAppId'"
  foreach ($r in $Roles) {
    $role = $sp.AppRoles | Where-Object Value -eq $r
    New-MgServicePrincipalAppRoleAssignment -ServicePrincipalId $ManagedIdentityObjectId `
      -PrincipalId $ManagedIdentityObjectId -ResourceId $sp.Id -AppRoleId $role.Id | Out-Null
    Write-Output "granted $r"
  }
}

# Microsoft Graph
Grant-AppRole '00000003-0000-0000-c000-000000000000' @(
  'User.Invite.All',        # POST /invitations
  'User.Read.All',          # find existing guests
  'Group.Read.All',         # groups delta
  'Sites.Selected'          # read/write the config lists on ONE site; then grant write on that site only (below)
)
# Exchange Online: app-only access, plus a directory role for recipient changes
Grant-AppRole '00000002-0000-0ff1-ce00-000000000000' @('Exchange.ManageAsApp')
$exRole = Get-MgDirectoryRole -Filter "displayName eq 'Exchange Recipient Administrator'"   # activate it first if missing
New-MgDirectoryRoleMemberByRef -DirectoryRoleId $exRole.Id -BodyParameter @{ '@odata.id' = "https://graph.microsoft.com/v1.0/directoryObjects/$ManagedIdentityObjectId" }

# SharePoint admin cmdlets (Connect-SPOService -ManagedIdentity) – role needed: VERIFY on Microsoft Learn before use.
# Optional, BETA: Policy.ReadWrite.B2BManagementPolicy for the allow-list update. Leave it out unless the client accepts beta.

Write-Output 'Next: POST /sites/{site-id}/permissions with role "write" for this identity (Sites.Selected).'
Write-Output 'Then, once: Set-SPOTenant -AppBypassInformationBarriers $true (decide this with security – it is tenant-wide).'
