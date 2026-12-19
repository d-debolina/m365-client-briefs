# Day 64 · GUEST – Governed, Unattended, Entra-invited, Segmented, Tested

**Two unattended Microsoft 365 automations in Azure Automation: guest provisioning from a SharePoint list, and
Information Barriers alignment for new Teams.** A fictional engineering firm, **Contoso Engineering**, does both by hand
today. Runbook 1 reads guest requests from a SharePoint list, checks the domain against approved and restricted rules,
skips people who already exist, invites the guest through Microsoft Graph, sets their address-book visibility in
Exchange Online and writes the status back. Runbook 2 reads a Graph groups delta, finds new Teams, and for the sites
security has authorised switches the group and the site from Implicit to Open, turns on guest People Picker
suggestions and sets sharing, never wider than the tenant.

The client won't hand over production credentials, so everything is built to be tested elsewhere: an **offline twin**
(`scripts/guest.py`) runs the same decisions against sample data, and both runbooks run with `-WhatIf` first.

> Everything here is fictional: tenant, people, domains, sites. The PowerShell runbooks are **samples, untested**:
> run them in a test tenant before anything else.

## What's inside
| Path | What it is |
|---|---|
| `data/guest_requests.csv` | 10 requests: valid, mixed case, restricted, existing guest, invalid email, duplicate, no sponsor, already completed |
| `data/domain_rules.csv`, `data/entra_allow_list.json` | approved / restricted domains and today's Entra allow list |
| `data/existing_users.json` | directory users the job must not invite again |
| `data/groups_delta.json`, `data/site_state.json`, `data/site_authorisations.csv` | a groups delta page, each site's IB mode / sharing, and which sites security approved |
| `scripts/guest.py` | offline twin of both runbooks: writes `out/guest-plan.csv`, `out/ib-plan.csv`, `out/audit-log.csv`, `out/run-report.md` |
| `scripts/make_data.py`, `scripts/diagram.py` | regenerate the data and the diagram |
| `runbooks/Invoke-GuestProvisioning.ps1` | runbook 1 (PowerShell 7.4, managed identity, retry on 429/503, idempotency key, `-WhatIf`) |
| `runbooks/Invoke-IBSiteAlignment.ps1` | runbook 2 (PowerShell 5.1, groups delta with a saved delta link, group + site kept in the same mode) |
| `runbooks/Grant-ManagedIdentityPermissions.ps1` | one-off permission grants (Graph, Exchange, Sites.Selected) |
| `docs/permissions.md` | every permission, role, tenant setting and runtime, and why |
| `docs/deployment-and-rollback.md` | deployment steps, 11 test cases, rollback |
| `tests/test_guest.py` | 5 tests |
| `architecture.*` | diagram (PNG / SVG / editable DOT) |

## How to use
1. `python scripts/guest.py` → guests: 3 invite, 1 existing, 3 rejected, 1 on hold, 1 duplicate; allow-list addition
   `tailspin.example`. Sites: 2 change, 1 already aligned, 1 exception (Explicit), 1 not authorised, 2 ignored
2. Change a rule in `data/` and run it again; the plan and audit log follow
3. `python -m pytest tests` → 5 passed

Standard library only. Checked on Microsoft Learn on 19 Dec 2026: `User.Invite.All` for `POST /invitations` (no email
unless `sendInvitationMessage` is true); query `mail`, `userPrincipalName`, `otherMails` and `proxyAddresses` to find an
existing user first; the domain allow/deny list API (`b2bManagementPolicies`) is **beta only**; `Connect-ExchangeOnline
-ManagedIdentity` with `Exchange.ManageAsApp` + an Exchange role; guests are hidden from the GAL by default;
`Set-MailUser -HiddenFromAddressListsEnabled`; Teams sites become Implicit when IB is enabled for SharePoint; keep the
group's and the site's IB mode aligned; app-only callers need `AppBypassInformationBarriers`; `Connect-SPOService` now
supports `-ManagedIdentity`; `ShowPeoplePickerSuggestionsForGuestUsers` exists per site; a site's sharing can't be wider
than the tenant's; Azure Automation supports PowerShell 7.4, 7.6 and 5.1 (7.1/7.2 retired 30 Sep 2026); honour
`Retry-After` on 429. Azure Automation: 500 job minutes a month included (azure.microsoft.com, re-check the per-minute rate).
