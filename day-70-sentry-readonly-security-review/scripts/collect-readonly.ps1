<#
  SENTRY read-only collection (untested sample; review before running).
  Sign in as the named guest with Reader / Security Reader / Backup Reader on the authorised subscriptions
  and Global Reader in Entra. Nothing here writes, installs or changes anything.
#>
param([string[]]$SubscriptionIds, [string]$OutDir = ".\export")
New-Item -ItemType Directory -Force -Path $OutDir | Out-Null

# --- Azure (Az.ResourceGraph) ---
Connect-AzAccount | Out-Null
foreach ($q in Get-ChildItem ..\queries\*.kql) {
    Search-AzGraph -Query (Get-Content $q -Raw) -Subscription $SubscriptionIds -First 1000 |
        Export-Csv (Join-Path $OutDir ($q.BaseName + ".csv")) -NoTypeInformation
}

# --- Entra ID / Microsoft 365 (Microsoft Graph PowerShell, read scopes only) ---
Connect-MgGraph -Scopes "User.Read.All","AuditLog.Read.All","Policy.Read.All","Directory.Read.All","RoleManagement.Read.Directory"
Get-MgUser -All -Property UserPrincipalName,UserType,AccountEnabled,SignInActivity |   # SignInActivity needs Entra ID P1/P2
    Select-Object UserPrincipalName,UserType,AccountEnabled,@{n='LastSuccessfulSignIn';e={$_.SignInActivity.LastSuccessfulSignInDateTime}} |
    Export-Csv (Join-Path $OutDir "entra-users.csv") -NoTypeInformation
Get-MgPolicyConditionalAccessPolicy -All | ConvertTo-Json -Depth 8 | Set-Content (Join-Path $OutDir "conditional-access.json")
Get-MgPolicyIdentitySecurityDefaultEnforcementPolicy | ConvertTo-Json | Set-Content (Join-Path $OutDir "security-defaults.json")
Get-MgOauth2PermissionGrant -All | ConvertTo-Json -Depth 4 | Set-Content (Join-Path $OutDir "oauth2-grants.json")

# --- Exchange Online (View-Only / Global Reader) ---
Connect-ExchangeOnline -ShowBanner:$false
Get-HostedOutboundSpamFilterPolicy | Select-Object Name,AutoForwardingMode | Export-Csv (Join-Path $OutDir "outbound-forwarding.csv") -NoTypeInformation
Get-Mailbox -ResultSize Unlimited | Where-Object { $_.ForwardingSmtpAddress -or $_.ForwardingAddress } |
    Select-Object UserPrincipalName,ForwardingSmtpAddress,ForwardingAddress | Export-Csv (Join-Path $OutDir "mailbox-forwarding.csv") -NoTypeInformation
# NOT possible with Global Reader: Get-InboxRule. Ask the client's admin to run it and mark the result client-supplied.

# --- SharePoint (Global Reader has read access to SharePoint Online PowerShell) ---
# Connect-SPOService -Url https://<tenant>-admin.sharepoint.com
# Get-SPOTenant | Select SharingCapability,DefaultSharingLinkType,RequireAnonymousLinksExpireInDays
Write-Host "Done. Run: python scripts/sentry.py after copying the files into data/ in the expected shape."
