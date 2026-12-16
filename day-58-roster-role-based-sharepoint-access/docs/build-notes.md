# ROSTER build notes

Fictional tenant: **Fabrikam Health Services** (`fabrikam-health.example`), 12 staff, 6 departments.
Checked on Microsoft Learn on 16 Dec 2026. Untested sample: try everything in a trial tenant first.

## 0. Ground rules agreed with the client
- No permission change without a line in `change-waves.csv` and the approver's OK.
- Access is granted to **Entra security groups**, never to people. Owners are groups too.
- No sharing below library level unless there is a written exception (and then it gets its own library).
- Patient information (PHI) lives only on sites labelled *Confidential - PHI* or *Highly confidential - PHI*.
- HIPAA: Microsoft's Business Associate Agreement is part of the Product Terms / Data Protection Addendum for
  covered entities. It doesn't make the tenant compliant by itself; the client's compliance officer owns that.

## 1. Audit (paid assessment)
| Source | What it shows | Licence |
|---|---|---|
| SharePoint admin center → Reports → **Data access governance** (sharing links, EEEU, permission state) | sites with Anyone / org-wide links, "Everyone except external users", unique permissions | SharePoint Advanced Management (included with Microsoft 365 Copilot licences, otherwise an add-on) |
| PnP PowerShell (`Get-PnPList`, `Get-PnPListItem` + `HasUniqueRoleAssignments`, `Get-PnPFileSharingLink`) | the same, item by item, any licence | none (needs your own Entra app registration for PnP) |
| Microsoft 365 admin center → Active users, Entra sign-in logs | leavers still enabled | none |
| Power Automate admin / Power Apps "data sources" | flows and apps that point at lists you plan to move | none |

Export the results to the CSV shape in `data/current_permissions.csv`, then run `python scripts/roster.py audit`.

## 2. Target design
- **Home** hub (communication site) + **Policies** read for everyone.
- One site per department, associated with the hub, navigation from the hub.
- Role groups from `data/role_matrix.csv` (members) and `data/target_access.csv` (what each group gets).
- Assigned groups maintained by the joiner/leaver flow, **or** Entra dynamic groups on `department` + `jobTitle`
  (needs Entra ID P1 for every member; Business Premium and E3 include P1). Check who can write those attributes
  before you trust them for access.
- Sensitivity labels on the PHI and HR sites (private, no guests). Restricted access control on the same sites so
  that an old link or a forgotten direct grant can't open them (SharePoint Advanced Management).

## 3. Waves (from `out/change-waves.csv`)
| Wave | What | Breaks anything? |
|---|---|---|
| 0 | create groups and empty sites | no |
| 1 | remove Anyone links, EEEU, leaver access | only access that should never have existed |
| 2 | move lists and files, repoint flows / Power BI (`data/dependencies.csv`), grant groups | test each dependency the same day |
| 3 | remove direct grants and org-wide links on the old locations, switch on Restricted access control | users who relied on a link must ask the owner |
| 4 | site access review every quarter | no |

Before wave 3, send each manager their slice of `out/access-diff.csv` ("Removed" and "Lowered" rows).

## 4. Joiner / mover / leaver flow
Trigger: **When an item is created or modified** on the HR site list *Staff Onboarding*
(columns: Person, Event = Joiner/Mover/Leaver, Department, Job title, Effective date, Processed).
1. Wait until the effective date (`Delay until`).
2. Look up the role groups for the department + job title (a small *Role matrix* list, same columns as the CSV).
3. Joiner: Office 365 Groups / Entra ID connector **Add user to group** for each group.
4. Mover: add the new groups, then remove the groups that no longer match.
5. Leaver: remove from all ROSTER groups, then create a Planner/To Do task for IT: block sign-in, revoke sessions,
   transfer OneDrive, check links the person created.
6. Set Processed = Yes and post a summary to the HR channel.
The connector actions run as the flow owner's connection, so use a dedicated service account that owns only
the ROSTER groups (not a Global Admin).

## 5. Quarterly review
- SharePoint Advanced Management **site access review**: owners of flagged sites get a review request from the
  data access governance report.
- Entra **access reviews** on the role groups need Entra ID P2 / ID Governance; without them, send owners the
  membership export from `out/group_membership.csv` and ask for sign-off.

## 6. Test plan
1. `python scripts/roster.py all` and `python -m pytest tests` (5 tests).
2. In the trial tenant: create two sites, one Anyone link and one direct grant, run the audit again, and check that
   both show up.
3. Add a test joiner in *Staff Onboarding*; check group membership and site access as that user (InPrivate window).
