# GUEST – deployment, testing and rollback (for the client's infrastructure team)

## Deploy
1. Create the Automation account (system-assigned managed identity is on by default).
2. Run `runbooks/Grant-ManagedIdentityPermissions.ps1` as an admin; grant `write` on the config site (Sites.Selected).
3. Create the four lists on the config site: Guest Requests, Domain Rules, Site Authorisations, Automation Log.
   Index the `Status` column on Guest Requests.
4. Import modules into the runtime environments (7.4 for runbook 1, 5.1 for runbook 2).
5. Create Automation variables: `GuestSiteId`, `TenantDomain`, `SpoAdminUrl`, `GroupsDeltaLink` (empty).
6. Import both runbooks. **First run with `-WhatIf`** and compare the output with `out/run-report.md` from the offline twin.
7. Schedules: runbook 1 every 15 minutes, runbook 2 hourly. Alert on failed jobs (Azure Monitor alert on job status).

## Test cases (all in `scripts/guest.py` and `tests/`)
| # | Case | Expected |
|---|---|---|
| 1 | Approved domain, new person | Invited, no email, GAL per request |
| 2 | Upper case + spaces in the email | Normalised, invited once |
| 3 | Restricted domain | Rejected, no call to Graph |
| 4 | Person already a guest | No invitation, GAL set |
| 5 | Same guest twice in one run | Second marked Duplicate |
| 6 | No sponsor | Needs info |
| 7 | Approved domain missing from the Entra allow list | Listed for an admin (or beta update if accepted) |
| 8 | New team, authorised, Implicit | Group + site Open, people picker on, sharing set |
| 9 | Authorised but Explicit / Owner Moderated | Exception, nothing changed |
| 10 | Requested sharing wider than the tenant | Capped at the tenant level |
| 11 | Rerun with nothing new | No changes (idempotent) |

## Rollback
- Runbook 1: disable the schedule. Guests created by a run are listed in the Automation Log (RunId); remove them with
  `Remove-MgUser` only after the sponsor confirms. Status columns can be reset to Pending to reprocess.
- Runbook 2: disable the schedule. For each CHANGE row in the log, set the group and site back
  (`Set-UnifiedGroup -InformationBarrierMode Implicit`, `Set-SPOSite -InformationBarriersMode Implicit`, previous
  `SharingCapability`). Clear `GroupsDeltaLink` only if you want a full resync.
