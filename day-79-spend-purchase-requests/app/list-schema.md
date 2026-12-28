# SharePoint lists for SPEND

All on one site, e.g. `/sites/Purchasing`. Fictional data in `data/`.

## Purchase Requests (main list)
| Column | Type | Notes |
|---|---|---|
| Title | Single line | What is being bought |
| RequestID | Single line | `PR-YYYY-0000`, set by the flow (not the app) |
| Department | Choice | Operations, Marketing, IT, HR, Facilities |
| Quantity | Number | Min 1 |
| UnitPrice | Currency | |
| Total | Currency | Written by the app as Quantity × UnitPrice; re-checked by the flow |
| Supplier | Single line | |
| Justification | Multiple lines | Required |
| Attachment | Attachments | Quote PDF |
| Status | Choice | Draft, Pending manager, Pending finance, Approved, Rejected by manager, Rejected by finance, Cancelled |
| ManagerDecisionAt / FinanceDecisionAt | Date and time | Written by the flow |
| ManagerComments / FinanceComments | Multiple lines | Copied from the approval response |
| ApprovalRunID | Single line | Flow run ID, so you can find the run quickly |

## Departments (lookup list)
Department, ManagerEmail, MonthlyBudget. Keep approvers here, **not** hard-coded in the flow.

## Approval Settings (key/value list)
FinanceApprover, FinanceThreshold, ReminderAfterHours, EscalateAfterHours.

## Permissions
- Break inheritance on the main list: Members get **Contribute**, but turn on *Advanced settings → Item-level permissions:
  Read items that were created by the user / Create items and edit items that were created by the user*.
- Managers and Finance see everything through a **Purchasing Approvers** group with Read.
- The flow's connection account (a service account) has Edit, so only the flow changes Status.
