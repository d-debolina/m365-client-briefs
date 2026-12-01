# Is the finance calendar feed using EWS? And how to replace it with Graph

## 1. Find out
- Microsoft 365 admin center → **Reports → Usage → Exchange → EWS usage**: lists the app IDs calling EWS and the
  SOAP actions (e.g. `CreateItem` on a calendar). Data is weekly and can take up to 10 days to show.
- Entra ID → **Enterprise applications** → look up the app ID; check its API permissions for
  `EWS.AccessAsUser.All` or `full_access_as_app` (Office 365 Exchange Online).
- Ask the database owner how it connects (EWS Managed API, "Exchange URL", `/EWS/Exchange.asmx` in config).

## 2. Target
Move the calendar to a **shared mailbox** (`Finance Calendar`). The database writes events with
Microsoft Graph: `POST /users/finance-calendar@contoso-capital.example/events`.

## 3. Give the app access to **only** that mailbox (RBAC for Applications)
Application permissions in Entra ID reach every mailbox. Grant the role in Exchange instead, scoped to one mailbox:

```powershell
# Link the Entra app's service principal to Exchange
New-ServicePrincipal -AppId <app-id> -ObjectId <enterprise-app-object-id> -DisplayName "Finance DB calendar writer"

# Scope = just the finance calendar mailbox
New-ManagementScope -Name "FinanceCalendarOnly" -RecipientRestrictionFilter "PrimarySmtpAddress -eq 'finance-calendar@contoso-capital.example'"

# Calendar write, inside that scope only
New-ManagementRoleAssignment -App <app-id> -Role "Application Calendars.ReadWrite" -CustomResourceScope "FinanceCalendarOnly"

# Prove it
Test-ServicePrincipalAuthorization -Identity <app-id> -Resource finance-calendar@contoso-capital.example
```

Remove any unscoped `Calendars.ReadWrite` consent from the app in Entra ID afterwards, or the scope means nothing.
RBAC for Applications replaces the older Application Access Policies.

## 4. Test
Create, update and cancel one event from the database's test system; confirm attendees get updates.
