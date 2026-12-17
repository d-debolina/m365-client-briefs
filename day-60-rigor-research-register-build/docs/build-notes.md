# RIGOR build notes

Checked on Microsoft Learn on 17 Dec 2026. Re-check before you publish or quote.

## The rule of this job
The client already approved the architecture, data model and views. Your job is to **implement it faithfully**,
find what would break **before** building, and get written approval for any change. `rigor.py validate` is that check.

## Milestone 1 – what the validator looks for
| Rule | Why |
|---|---|
| R1 counts (10 lists, 74 fields, 84 views) | proves you built what was signed off |
| R2 lookup targets exist | lookups must point at a list that is created first |
| R3 list view lookup threshold | SharePoint allows **12 joins per query** (lookup, person and projected lookup columns, plus Created By / Modified By). One approved view has 13 and would fail to load |
| R4 index the filter column | the **list view threshold is 5,000 items**; index columns you filter on while the list is small (adding an index is limited to lists under 20,000 items) |
| R6 internal names | the internal name is fixed once created; no spaces, keep it short |
| R7 / R8 no patient data | the brief forbids patient-identifiable data in Lists; sample data is synthetic |
| R10 confidentiality | item-level permissions create one **unique security scope** per item (limit 50,000 per list, keep far lower). Propose a restricted library instead, with approval |

## Reference numbers
Don't use a calculated column with `[ID]` (it isn't reliable on create). Flow F01 runs on item created and writes
`RES-` + year + `formatNumber(ID,'0000')`. IDs never repeat, so there are no clashes when two people save at once.

## Flows (all standard connectors)
SharePoint, Outlook, Teams, Approvals, Planner and Power Automate Management are standard connectors, so a
Microsoft 365 licence covers them. Each Microsoft 365-licensed user gets **6,000 Power Platform requests per 24 hours**
for their flows (Power Automate Premium: 40,000). Eight flows for one research office stay well inside that.

Every flow uses the same pattern:
1. **Try** scope with the real work
2. **Catch** scope, *run after* = has failed / has timed out: filter `result('Try')` for the failed action, write a row to the
   **Errors** list (flow name, run URL, item, message) and post to the Teams channel
3. Exponential **retry policy** on SharePoint and Outlook actions
4. **Trigger conditions** so "item modified" flows only run when Status actually changed (saves runs and avoids loops)

F08 is the safety net: hourly, it lists failed runs of F01–F07 and posts a summary.

Run production flows under a dedicated service account (or service principal connections where supported), never the freelancer's account.

## Access for the implementer
Least privilege, time-limited: build in a **dev site**, move with provision scripts / flow solutions, no Global Admin.
The build group `sg-rigor-build-temp` is removed at handover (UAT step in `uat-script.csv`).

## Out of scope / risks to raise
- Lists aren't a clinical data store. Raw datasets stay in the approved data platform; the Data Management Plans list only says *where*.
- 84 views is a lot to maintain; propose personal filtered views or a Power BI report for portfolio reporting in phase 2.
- Lookups to lists in other sites aren't supported; everything must live in one site.
