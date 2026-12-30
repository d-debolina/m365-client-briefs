# LOBBY flows

## LOBBY-1 Intake (automated)
**Trigger:** *When a new email arrives in a shared mailbox (V2)* · Mailbox `purchasing@…` · **Only with Attachments = No**
(so PDF-less emails are caught too) · **Include Attachments = Yes** (otherwise the content is null and *Create file* fails with 400).

1. **Get items** on Purchase Requests, filter `MessageId eq '<InternetMessageId>'`. If one exists → **Terminate (Succeeded)**. Duplicate guard.
2. **Filter array** attachments where `endsWith(toLower(item()?['name']), '.pdf')`.
3. **Get items** on Suppliers, filter `EmailDomain eq '<last(split(From,'@'))>'`.
4. **Condition:** PDF found *and* supplier found?
   - **No** → *Create item* (Status = Needs review, reason in Comments) and post to the purchasing desk. Stop.
   - **Yes** → *Create file* in `Incoming/` named `<MessageId-hash>-<original name>.pdf`, then *Create item* (Status = New, Document link, MessageId).
5. Call **LOBBY-2** (child flow) with the item ID.

Note: `.msg`, `.eml` and `.ics` attachments are not returned by the Outlook trigger. PDFs are fine.

## LOBBY-2 Approve and file (child flow)
1. *Get item* → *Get items* on Approvers for the department.
2. **Start and wait for an approval** · type *Approve/Reject – First to respond* · Assigned to = approver ·
   Attachments Name 1 = file name, Attachments Content 1 = *Get file content*.
   The approval email carries attachments up to **5 MB**; bigger files are shown in the Power Automate approvals centre.
3. If Amount > SecondApprovalAbove and outcome = Approve → a second **Start and wait for an approval** for the general manager.
   (Two actions instead of one *Sequential* approval, so the second step only happens when it's needed.)
4. **Approved:** Reference = `concat('PR-', formatDateTime(utcNow(),'yyyy'), '-', formatNumber(<ID>,'00000'))` →
   *Move file* to `Approved/yyyy/MM/<Supplier>/<Reference>.pdf` → *Update item* (Status, Reference, ApprovedBy, ApprovedOn, Document) →
   *Send an email (V2)* with the filed PDF to the purchasing desk.
5. **Rejected:** *Update item* (Status = Rejected, Comments) → *Move file* to `Rejected/`.
6. **Error handling:** a *Scope* "Try" with a "Catch" scope (*Configure run after: has failed, has timed out*) that sets Status = Needs review and posts the run URL to the purchasing desk.

## LOBBY-3 Daily events briefing (scheduled, 07:30)
*Get items* on the Events list where `Date eq today` → build the lines (see `scripts/lobby.py → briefing`) →
*Post message in a chat or channel* · Post as **Flow bot** · standard channel.
(Office 365 Connectors / incoming webhooks in Teams were retired in 2026: use the Teams connector or a Workflows webhook.)

## LOBBY-4 Restaurant tables (scheduled, every 3 hours, later phase)
Depends on the reservation system's API or export. Map whatever it returns to `data/reservations-snapshot.json`,
then post the summary (`tables_post`). An HTTP action is premium: budget one Power Automate Premium licence
for the flow owner, or a Process licence for the flow.
