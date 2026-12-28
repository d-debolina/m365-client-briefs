# SPEND approval flow (Power Automate, standard connectors only)

**Trigger:** SharePoint *When an item is created* on Purchase Requests, with a trigger condition
`@equals(triggerOutputs()?['body/Status/Value'], 'Pending manager')`.

1. **Get items** on Departments, filter `Title eq '<Department>'` → manager email.
   **Get items** on Approval Settings → Finance approver and threshold.
2. **Compose RequestID**: `PR-<year>-<ID padded to 4>` and **Update item** (RequestID, ApprovalRunID).
3. **Re-check Total** = Quantity × UnitPrice. If different, set Status back to Draft and tell the requester.
4. **Self-approval guard:** if the requester *is* the manager, skip step 5 (and note it on the item).
5. **Start and wait for an approval** – *Approve/Reject – First to respond*, Assigned to = manager,
   Details in Markdown (item, total, supplier, justification, link to the item).
   - Reject → Update item (Status = Rejected by manager, comments, date) → Teams *Post message in a chat* + email to requester. Stop.
   - Approve → Update item (Status = Pending finance, ManagerDecisionAt).
6. **Finance step** (if Total ≥ FinanceThreshold): second *Start and wait for an approval*, Assigned to = Finance.
   - Approve → Status = Approved; Reject → Status = Rejected by finance. Notify the requester either way.
7. **Reminders:** use *Create an approval* + *Wait for an approval* inside a **parallel branch** with a
   *Delay* of ReminderAfterHours that posts a Teams reminder, and escalates to Finance after EscalateAfterHours.

Why two approval actions instead of one *Sequential approval*? You get a status update and a requester
notification between the steps, and Finance can be skipped for small amounts. (The sequential type also can't
assign the same approver to two steps.)

**Error handling:** a *Scope* "Try" plus a "Catch" scope with *Configure run after = has failed / timed out*
that sets Status = Draft, writes the run link and emails the app owner.

**Flow run timeout:** cloud flow runs last up to 30 days. Approvals left longer than that time out, so the
escalation branch matters.
