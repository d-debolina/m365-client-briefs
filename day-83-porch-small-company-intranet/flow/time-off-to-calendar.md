# PORCH-1: Time off / remote work → approval → company calendar

All standard connectors (SharePoint, Approvals, Office 365 Users, Office 365 Outlook): covered by Microsoft 365 licences.

1. **Trigger:** *When an item is created* (Time Off requests).
2. **Get manager (V2)** for the Person's email. No manager → assign to the Operations & HR manager (and log it: fix Entra ID).
3. **Start and wait for an approval** · *Approve/Reject – First to respond* · Details: type, dates (not required to show the reason to anyone but the manager).
4. **Update item** → Status = Approved / Rejected; email the requester.
5. **Approved** → **Create item** in Company Calendar:
   Title = `<Name> – Away` (Time off) or `<Name> – Working remotely`, Start/End, Category = Type, SourceRequest = ID.
   The **Reason is never copied**. That's the privacy rule `scripts/porch.py → calendar_entry` tests.
6. **PORCH-2** (*When an item is created or modified* on Time Off requests, Status changed to Cancelled/Rejected after approval) →
   find the calendar item by SourceRequest and delete or mark it. Keep this flow small and owned by the same service account.

Paid holidays, court dates and council meetings are typed straight into Company Calendar by an office coordinator.
