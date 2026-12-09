# SETTLE: check aliases and DKIM after the domain switch (ExchangeOnlineManagement module, fictional domains).
param([string]$Old = "fabrikamtax.example", [string]$New = "fabrikam-cpa.example")
Connect-ExchangeOnline -ShowBanner:$false

# 1. Every mailbox: primary on the new domain, old address still there as an alias (lowercase smtp:)
Get-EXOMailbox -ResultSize Unlimited -Properties EmailAddresses, PrimarySmtpAddress, UserPrincipalName |
  ForEach-Object {
    [pscustomobject]@{
      User        = $_.UserPrincipalName
      PrimaryOK   = $_.PrimarySmtpAddress -like "*@$New"
      OldAliasOK  = [bool]($_.EmailAddresses | Where-Object { $_ -clike "smtp:*@$Old" })
    }
  } | Format-Table -AutoSize

# 2. DKIM: copy the CNAME targets from here into DNS, then enable signing once they resolve
Get-DkimSigningConfig -Identity $New | Format-List Domain, Enabled, Status, Selector1CNAME, Selector2CNAME
# After DNS is in place:
# Set-DkimSigningConfig -Identity $New -Enabled $true
