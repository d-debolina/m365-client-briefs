# PORCH lists and libraries

## Company Calendar (Events list, public)
| Column | Type | Notes |
|---|---|---|
| Title | Single line | "Casey Muller – Away", "City council – historic district hearing" |
| Start / End | Date and time | Events web part reads these |
| Category | Choice | Paid holiday · Time off · Remote work · Public engagement · Company event |
| Owner | Person | Optional |
| Location | Single line | |
| SourceRequest | Single line | ID from Time Off requests, so the flow can update/remove the entry |

## Time Off requests (private source)
Advanced settings → **Read access: Read items that were created by the user** · **Create and edit access: Create items and edit items that were created by the user**.
Managers get read-all through a SharePoint group with *Read* plus a view filtered to their team.
| Column | Type |
|---|---|
| Person | Person (defaults to `[Me]` in the form) |
| Type | Choice: Time off · Remote work |
| Start / End | Date |
| Reason | Multi-line, **never copied** to the calendar |
| Status | Choice: Pending · Approved · Rejected (set by the flow) |

## SOP library
Content type **SOP** with columns SopId, Area (Choice), Owner (Person), Last reviewed (Date), Review every (months), Next review (calculated).
Versioning: major + minor versions, **content approval on**, so drafts are only visible to editors and approvers until published.
Permissions: everyone *Read*; **SOP Editors** group *Edit*.

## HR & Payroll library
Unique permissions (stop inheriting): Operations & HR manager and Managing Director only. No sharing links to "People in your organisation".
