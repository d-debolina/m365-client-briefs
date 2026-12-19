# GUEST – roles, permissions and licences

Checked on Microsoft Learn on 19 Dec 2026. Anything marked **verify** wasn't confirmed there.

| Need | Grant to the managed identity | Why |
|---|---|---|
| Invite guests | Graph `User.Invite.All` (application) | Least-privileged permission for `POST /invitations` |
| Find existing users | Graph `User.Read.All` | Avoid a second invitation for someone already in the directory |
| New teams | Graph `Group.Read.All` | `GET /groups/delta`; filter `resourceProvisioningOptions` in code (delta can't filter on it) |
| Group's site | Graph `Sites.Read.All`, or `Sites.Selected` + per-site grant | `GET /groups/{id}/sites/root` |
| Config lists (requests, rules, authorisations, log) | Graph `Sites.Selected` + `write` on the one config site | Least privilege: the identity can't touch any other site through Graph |
| GAL visibility, group IB mode | Exchange `Exchange.ManageAsApp` + Entra role **Exchange Recipient Administrator** | `Connect-ExchangeOnline -ManagedIdentity`, `Set-MailUser`, `Set-UnifiedGroup` |
| Site IB mode, people picker, sharing | SharePoint admin access for `Connect-SPOService -ManagedIdentity` (**verify** the exact role) | `Set-SPOSite` |
| Reach IB-protected sites app-only | Tenant setting `Set-SPOTenant -AppBypassInformationBarriers $true` | App-only callers are blocked from IB sites by default. Tenant-wide: decide with security |
| Allow-list update (optional) | Graph `Policy.ReadWrite.B2BManagementPolicy` | **Beta API** (`/policies/b2bManagementPolicies`), not supported in production. Default: report the domain, an admin adds it |

## Licences
- **Azure Automation:** 500 job minutes a month free, then pay per minute (re-check the live pricing page before quoting).
- **Information Barriers:** needs a qualifying Microsoft 365 enterprise / compliance plan. Check the current plan list
  (aka.ms/M365EnterprisePlans) for the client's SKUs; don't assume.
- **Guests:** Microsoft Entra External ID bills by monthly active users above the free allowance. Check the pricing page.

## Runtimes
- Runbook 1: PowerShell **7.4** (7.1 and 7.2 lost Azure Automation support on 30 Sep 2026). On 7.6, import
  PowerShellGet and PackageManagement too, or ExchangeOnlineManagement 3.x can fail.
- Runbook 2: PowerShell **5.1**, because the SharePoint Online Management Shell needs Windows PowerShell
  compatibility mode on 7.x. Alternative: PnP.PowerShell on 7.4 with your own Entra app + certificate
  (`Sites.FullControl.All`), community-supported.
