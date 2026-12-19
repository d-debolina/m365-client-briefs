<#
.SYNOPSIS
  GUEST runbook 1 – guest user provisioning from a SharePoint list. SAMPLE, UNTESTED: run it in a test tenant first.
.DESCRIPTION
  Azure Automation, PowerShell 7.4 runtime, system-assigned managed identity. Modules: Microsoft.Graph.Authentication,
  Microsoft.Graph.Identity.SignIns, ExchangeOnlineManagement (on 7.6, also import PowerShellGet + PackageManagement).
  Decisions mirror scripts/guest.py – change the rules there first and keep both in step.
  Every write is behind -WhatIf, so the infrastructure team can run a dry run in production safely.
#>
[CmdletBinding(SupportsShouldProcess)]
param(
  [string]$SiteId        = (Get-AutomationVariable -Name 'GuestSiteId'),     # site that holds the lists
  [string]$TenantDomain  = (Get-AutomationVariable -Name 'TenantDomain'),    # contoso.onmicrosoft.com
  [string]$RedirectUrl   = 'https://myapps.microsoft.com',
  [switch]$UpdateAllowList                                                   # uses a BETA Graph API, off by default
)
$ErrorActionPreference = 'Stop'
$runId = 'run-' + (Get-Date -Format 'yyyyMMddTHHmm')

function Invoke-WithRetry([scriptblock]$Call, [int]$Max = 5) {
  for ($i = 1; $i -le $Max; $i++) {
    try { return & $Call }
    catch {
      $resp = $_.Exception.Response
      $code = if ($resp) { [int]$resp.StatusCode } else { 0 }
      if ($code -notin 429, 503, 504 -or $i -eq $Max) { throw }
      $wait = if ($resp.Headers.RetryAfter.Delta) { [int]$resp.Headers.RetryAfter.Delta.TotalSeconds } else { [math]::Pow(2, $i) }
      Write-Output "Throttled ($code), waiting $wait s"; Start-Sleep -Seconds $wait
    }
  }
}

function Get-Key([string]$RequestId, [string]$Email) {
  $bytes = [Text.Encoding]::UTF8.GetBytes(("$RequestId|$Email").Trim().ToLower())
  -join ([Security.Cryptography.SHA256]::Create().ComputeHash($bytes)[0..7] | ForEach-Object { $_.ToString('x2') })
}

function Set-RequestStatus($Item, $Status, $Message, $Key) {
  $body = @{ Status = $Status; Message = $Message; ProcessingKey = $Key } | ConvertTo-Json
  if ($PSCmdlet.ShouldProcess("request $($Item.id)", "status = $Status")) {
    Invoke-WithRetry { Invoke-MgGraphRequest -Method PATCH -Uri "v1.0/sites/$SiteId/lists/Guest Requests/items/$($Item.id)/fields" -Body $body }
  }
}

Connect-MgGraph -Identity -NoWelcome
Connect-ExchangeOnline -ManagedIdentity -Organization $TenantDomain -ShowBanner:$false

# Config lists
$rules = @{}
(Invoke-MgGraphRequest -Uri "v1.0/sites/$SiteId/lists/Domain Rules/items?expand=fields&`$top=999").value |
  ForEach-Object { $rules[$_.fields.Domain.ToLower()] = $_.fields.Rule }

# Pending requests (index the Status column, or the filter needs the Prefer header below)
$pending = (Invoke-MgGraphRequest -Uri "v1.0/sites/$SiteId/lists/Guest Requests/items?expand=fields&`$filter=fields/Status eq 'Pending'" `
            -Headers @{ Prefer = 'HonorNonIndexedQueriesWarningMayFailRandomly' }).value

$seen = @{}; $newDomains = @()
foreach ($item in $pending) {
  $f = $item.fields
  $email = "$($f.GuestEmail)".Trim().ToLower()
  $key = Get-Key $item.id $email
  if ($f.ProcessingKey -eq $key) { continue }                          # already handled by an earlier run
  $domain = ($email -split '@')[-1]
  try {
    if ($email -notmatch '^[^@\s]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$') { Set-RequestStatus $item 'Rejected' 'Not a valid email address' $key; continue }
    if (-not $f.Sponsor)        { Set-RequestStatus $item 'Needs info' 'No sponsor' $key; continue }
    if ($seen[$email])          { Set-RequestStatus $item 'Duplicate' 'Same guest earlier in this run' $key; continue }
    if ($rules[$domain] -eq 'Restricted') { Set-RequestStatus $item 'Rejected' "Domain $domain is restricted" $key; continue }
    if ($rules[$domain] -ne 'Approved')   { Set-RequestStatus $item 'Needs domain approval' "Domain $domain not in Domain Rules" $key; continue }
    $seen[$email] = $true; $newDomains += $domain

    # Existing user? (Microsoft's documented filter for "already invited")
    $filter = "mail eq '$email' or userPrincipalName eq '$email' or otherMails/any(x:x eq '$email') or proxyAddresses/any(x:x eq 'SMTP:$email')"
    $existing = (Invoke-MgGraphRequest -Uri "v1.0/users?`$filter=$([uri]::EscapeDataString($filter))&`$select=id,userType" `
                 -Headers @{ ConsistencyLevel = 'eventual' }).value | Select-Object -First 1
    if (-not $existing -and $PSCmdlet.ShouldProcess($email, 'invite guest')) {
      $inv = Invoke-WithRetry { New-MgInvitation -InvitedUserEmailAddress $email -InvitedUserDisplayName $f.GuestDisplayName `
                                  -InviteRedirectUrl $RedirectUrl -SendInvitationMessage:$false }
      $existing = @{ id = $inv.InvitedUser.Id }
    }
    if ($existing) {
      # Guests are hidden from the GAL by default. The mail user can take a minute to appear after the invitation.
      $hide = $f.ShowInGAL -ne 'Yes'
      if ($PSCmdlet.ShouldProcess($email, "HiddenFromAddressListsEnabled = $hide")) {
        Invoke-WithRetry { Set-MailUser -Identity $existing.id -HiddenFromAddressListsEnabled $hide }
      }
    }
    Set-RequestStatus $item 'Completed' 'Guest ready' $key
  } catch {
    Write-Error "Request $($item.id) failed: $($_.Exception.Message)" -ErrorAction Continue
    Set-RequestStatus $item 'Failed' $_.Exception.Message ''          # empty key -> retried next run
  }
}

if ($UpdateAllowList -and $newDomains) {
  # BETA: /policies/b2bManagementPolicies isn't in v1.0 and Microsoft doesn't support beta in production.
  # Default: list the domains in the run report and let an admin add them in External collaboration settings.
  Write-Output "Allow-list candidates (beta update requested): $($newDomains | Sort-Object -Unique)"
}
Write-Output "$runId done: $($pending.Count) pending processed"
