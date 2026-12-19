<#
.SYNOPSIS
  GUEST runbook 2 – new Teams: Information Barriers Implicit -> Open for authorised sites. SAMPLE, UNTESTED.
.DESCRIPTION
  Azure Automation, PowerShell 5.1 runtime (the SharePoint Online Management Shell needs Windows PowerShell
  compatibility on 7.x, which isn't documented for the Automation sandbox). System-assigned managed identity.
  Modules: Microsoft.Graph.Authentication, ExchangeOnlineManagement, Microsoft.Online.SharePoint.PowerShell.
  Prerequisites (see docs/permissions.md): Set-SPOTenant -AppBypassInformationBarriers $true, otherwise app-only
  calls can't reach IB-protected sites. Test "Implicit -> Open" on your tenant first: Microsoft documents the mode
  values but no direct example of setting Open on an Implicit Teams site.
#>
[CmdletBinding(SupportsShouldProcess)]
param(
  [string]$AdminUrl     = (Get-AutomationVariable -Name 'SpoAdminUrl'),
  [string]$TenantDomain = (Get-AutomationVariable -Name 'TenantDomain'),
  [string]$SiteId       = (Get-AutomationVariable -Name 'GuestSiteId')
)
$ErrorActionPreference = 'Stop'
$order = 'Disabled','ExistingExternalUserSharingOnly','ExternalUserSharingOnly','ExternalUserAndGuestSharing'

Connect-MgGraph -Identity -NoWelcome
Connect-ExchangeOnline -ManagedIdentity -Organization $TenantDomain -ShowBanner:$false
Connect-SPOService -Url $AdminUrl -ManagedIdentity

$tenantSharing = (Get-SPOTenant).SharingCapability.ToString()
$auth = @{}
(Invoke-MgGraphRequest -Uri "v1.0/sites/$SiteId/lists/Site Authorisations/items?expand=fields&`$top=999").value |
  Where-Object { $_.fields.Authorised -eq 'Yes' } | ForEach-Object { $auth[$_.fields.MailNickname] = $_.fields.TargetSharing }

# Incremental: start from the saved delta link (first run: full sync with $select)
$link = Get-AutomationVariable -Name 'GroupsDeltaLink'
if (-not $link) { $link = 'v1.0/groups/delta?$select=id,displayName,mailNickname,resourceProvisioningOptions' }
$changes = @()
do {
  $page = Invoke-MgGraphRequest -Uri $link
  $changes += $page.value
  $link = $page.'@odata.nextLink'
  $delta = $page.'@odata.deltaLink'
} while ($link)

foreach ($g in $changes) {
  if ($g.'@removed' -or ('Team' -notin $g.resourceProvisioningOptions)) { continue }
  if (-not $auth.ContainsKey($g.mailNickname)) { Write-Output "LEAVE $($g.displayName): not authorised"; continue }
  try {
    $siteUrl = (Invoke-MgGraphRequest -Uri "v1.0/groups/$($g.id)/sites/root?`$select=webUrl").webUrl
    $site = Get-SPOSite -Identity $siteUrl
    if ($site.InformationBarriersMode -notin 'Implicit','Open') {
      Write-Output "EXCEPTION $($g.displayName): mode $($site.InformationBarriersMode) – not changed"; continue
    }
    $target = $auth[$g.mailNickname]
    if ($order.IndexOf($target) -gt $order.IndexOf($tenantSharing)) { $target = $tenantSharing }   # never wider than tenant
    if ($PSCmdlet.ShouldProcess($siteUrl, 'IB Open + guest people picker + sharing')) {
      # Keep the group and the site in the same mode (Microsoft's guidance) – group first, then site.
      Set-UnifiedGroup -Identity $g.id -InformationBarrierMode Open
      Set-SPOSite -Identity $siteUrl -InformationBarriersMode Open
      Set-SPOSite -Identity $siteUrl -ShowPeoplePickerSuggestionsForGuestUsers $true
      Set-SPOSite -Identity $siteUrl -SharingCapability $target
    }
    Write-Output "CHANGE $($g.displayName): Open, people picker on, sharing $target"
  } catch {
    Write-Error "$($g.displayName): $($_.Exception.Message)" -ErrorAction Continue   # picked up again: site will still be Implicit
  }
}
if ($delta -and -not $WhatIfPreference) { Set-AutomationVariable -Name 'GroupsDeltaLink' -Value $delta }
