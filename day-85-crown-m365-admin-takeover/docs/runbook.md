# CROWN runbook – take over a Microsoft 365 tenant safely (Microsoft Graph PowerShell)

Checked on Microsoft Learn, 31 Dec 2026. Read-only first; every change in the order from `out/takeover-plan.md`.

```powershell
Connect-MgGraph -Scopes "Directory.Read.All","RoleManagement.Read.Directory","AuditLog.Read.All"

# Who holds Global Administrator today?
$ga = Get-MgDirectoryRole -Filter "displayName eq 'Global Administrator'"
Get-MgDirectoryRoleMember -DirectoryRoleId $ga.Id | ForEach-Object { Get-MgUser -UserId $_.Id -Property UserPrincipalName,AccountEnabled,SignInActivity } |
  Select UserPrincipalName, AccountEnabled, @{n='LastSignIn';e={$_.SignInActivity.LastSignInDateTime}}

# Which admins have no MFA method registered?
Get-MgReportAuthenticationMethodUserRegistrationDetail -Filter "isAdmin eq true" | Select UserPrincipalName, IsMfaRegistered, MethodsRegistered
```

**Break-glass accounts (two):** cloud-only, `*.onmicrosoft.com`, no licence, not tied to a person, permanent Global
Administrator, protected with passkeys (FIDO2). Mandatory MFA for the admin portals applies to them too, which is
why a passkey and not "excluded from MFA" is the modern answer. Alert on every sign-in. Test them twice a year.

**Named admin:** the owner gets a *separate* admin account. Their daily mailbox account stays a normal user.

**Leaver:** block sign-in → revoke sessions → convert the mailbox to a shared mailbox and give the owner access →
remove the licence (a shared mailbox under 50 GB doesn't need one). Remove roles only after the new admins work.

**Billing:** move Billing Administrator (and the payment method contact) to the owner's admin account.

**Nice next step (licence-dependent):** Privileged Identity Management needs Microsoft Entra ID P2 or ID Governance.
Microsoft 365 Business Premium includes Entra ID P1 (Conditional Access), not P2.
