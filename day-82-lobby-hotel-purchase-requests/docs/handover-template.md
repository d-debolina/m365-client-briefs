# Flow handover sheet (one per flow)

| Field | LOBBY-1 Intake (example) |
|---|---|
| Purpose | Turn supplier PDFs in the purchasing mailbox into tracked purchase requests |
| Owner (business) | Purchasing desk lead |
| Owner (technical) | Service account `svc-flows@…`, co-owner: IT admin |
| Trigger | New email in shared mailbox `purchasing@…` |
| Connectors | Office 365 Outlook, SharePoint, Approvals, Teams (all standard) |
| Lists / libraries | Purchase Requests, Suppliers, Approvers · library Purchase Requests |
| Error handling | Catch scope → Status = Needs review + Teams post with run link |
| What to check weekly | Items in *Needs review* · failed runs in the flow's 28-day run history |
| How to change an approver | Edit the Approvers list. No flow change |
| Test evidence | `out/intake.csv` expectations + two-person pilot test log |
