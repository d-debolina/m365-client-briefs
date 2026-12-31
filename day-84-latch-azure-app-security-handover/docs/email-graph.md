# Email: SMTP AUTH with a password → Microsoft Graph sendMail with the app's managed identity

Why now: Exchange Online starts turning **SMTP AUTH Basic authentication off by default** from late January 2027
(gradual rollout; per-mailbox exemptions possible only until 31 March 2027, Exchange Team blog, 16 Dec 2026).
The app sends as `programs@contoso.example` with a password, so it will stop sending.

## 1. Give the app identity permission to send as ONE mailbox (RBAC for Applications in Exchange Online)
Application Access Policies are legacy; RBAC for Applications replaces them. Don't also grant tenant-wide
`Mail.Send` in Entra ID: the two are additive, and the Entra grant would cancel the scoping.

```powershell
Connect-ExchangeOnline
# Pointer to the App Service managed identity (AppId and ObjectId from Entra → Enterprise applications)
New-ServicePrincipal -AppId <appId> -ObjectId <enterpriseAppObjectId> -DisplayName "app-contoso-programs"
New-ManagementScope -Name "Programs sender only" -RecipientRestrictionFilter "PrimarySmtpAddress -eq 'programs@contoso.example'"
New-ManagementRoleAssignment -App <appId> -Role "Application Mail.Send" -CustomResourceScope "Programs sender only"
Test-ServicePrincipalAuthorization -Identity <appId> -Resource programs@contoso.example   # InScope = True
```
Permission changes can take 30 minutes to 2 hours to apply (cache). Check parameter names on Learn before running.

## 2. Send with a token, not a password (C#, works with the Azure.Identity package)
```csharp
var cred = new ManagedIdentityCredential();            // no secret to store or rotate
var token = await cred.GetTokenAsync(new(new[] { "https://graph.microsoft.com/.default" }));
http.DefaultRequestHeaders.Authorization = new("Bearer", token.Token);
var body = new {
  message = new {
    subject = "Welcome to your programme",
    body = new { contentType = "HTML", content = html },
    toRecipients = new[] { new { emailAddress = new { address = to } } }
  },
  saveToSentItems = true
};
var r = await http.PostAsJsonAsync("https://graph.microsoft.com/v1.0/users/programs@contoso.example/sendMail", body);
r.EnsureSuccessStatusCode();                           // 202 Accepted
```
Keep a feature flag (`Email__Provider = Smtp | Graph`) so the switch can be rolled back during launch week.

## 3. Then
- Remove `Smtp__User` / `Smtp__Password` from app settings and reset the mailbox password.
- If the app ever sends bulk or marketing mail to many external recipients, Exchange Online sending limits apply;
  look at Azure Communication Services Email for that instead.
