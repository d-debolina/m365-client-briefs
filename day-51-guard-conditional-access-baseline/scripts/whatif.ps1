<#
.SYNOPSIS
  GUARD: ask Microsoft Entra which Conditional Access policies would apply to one sign-in
  (the What If evaluation API, conditionalAccessRoot: evaluate). Read-only.

.EXAMPLE
  ./whatif.ps1 -UserId <object-id-of-test-user> -AppId 00000003-0000-0ff1-ce00-000000000000 -ClientApp browser -Country DE
  (00000003-0000-0ff1-ce00-000000000000 = SharePoint Online. Groups of apps such as "Office 365" don't match: give an app ID.)
  Untested sample: run it in a trial tenant first.
#>
param(
  [Parameter(Mandatory)][string]$UserId,
  [Parameter(Mandatory)][string]$AppId,
  [ValidateSet('browser','mobileAppsAndDesktopClients','exchangeActiveSync','other')][string]$ClientApp = 'browser',
  [string]$Country = 'DE',
  [ValidateSet('none','low','medium','high')][string]$SignInRisk = 'none',
  [ValidateSet('windows','macOS','iOS','android','linux')][string]$Platform = 'windows'
)
Import-Module Microsoft.Graph.Identity.SignIns
Connect-MgGraph -Scopes 'Policy.Read.ConditionalAccess' -NoWelcome

$body = @{
  signInIdentity   = @{ '@odata.type' = '#microsoft.graph.userSignIn'; userId = $UserId }
  signInContext    = @{ '@odata.type' = '#microsoft.graph.applicationContext'; includeApplications = @($AppId) }
  signInConditions = @{ clientAppType = $ClientApp; country = $Country; signInRiskLevel = $SignInRisk; devicePlatform = $Platform }
  appliedPoliciesOnly = $true
}
Test-MgIdentityConditionalAccess -BodyParameter $body |
  Select-Object DisplayName, State, PolicyApplies,
    @{n='Grant'; e={ ($_.GrantControls.BuiltInControls -join ',') + ' ' + $_.GrantControls.AuthenticationStrength.DisplayName }} |
  Format-Table -AutoSize
