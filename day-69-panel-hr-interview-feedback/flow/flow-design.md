# PANEL – the three cloud flows (standard connectors only)

All three live in one **solution** ("PANEL") so they move between environments together. Use
**connection references** owned by a service account (for example `svc-hr-flows`), not a person's account.

## Flow 1 – Capture (automated)
1. **When a new response is submitted** (Microsoft Forms). Group forms don't appear in the drop-down:
   paste the ID after `FormId=` from the form's edit URL.
2. **Get response details** (same form, *Response Id* from the trigger).
3. **Get items** on `Interviews`, filter `Title eq '<Interview ID>' and Interviewer/EMail eq '<Responders' Email>'`.
4. **Condition**: no match → post a Teams message to HR ("feedback for an interview we can't find") and stop.
5. **Create item** in `InterviewFeedback`; **Update item** on the Interviews row: `FeedbackStatus = Received`.
6. **Get items** on `Interviews` for the same interview where `FeedbackStatus ne 'Received'`. If none are left,
   call Flow 3 (child flow) with the interview ID.

## Flow 2 – Nudge (scheduled, every hour on working days)
1. **Recurrence**: every 1 hour, Monday–Friday, 08:00–18:00 in the HR team's time zone.
2. **Get items** on `Interviews` where `FeedbackStatus eq 'Waiting'` and `InterviewEnd le addHours(utcNow(), -24)`.
3. **Apply to each** → **Switch** on `RemindersSent`:
   - `0` and ≥ 24 h → **Post card in a chat or channel** (Post as *Flow bot*, Post in *Chat with Flow bot*,
     recipient = Interviewer) using `reminder-card.json` · `RemindersSent = 1`.
   - `1` and ≥ 48 h → same card, plus a chat message to the hiring manager · `RemindersSent = 2`.
   - `2` and ≥ 72 h → post in the HR channel · `FeedbackStatus = Escalated`.
4. The card only has an **Action.OpenUrl** button (the pre-filled form link). Cards that don't use a
   *wait for a response* action can't collect input, so the form stays the single place feedback is entered.

## Flow 3 – Consolidate (child flow, *Manually trigger a flow* with an Interview ID input)
1. **Get items** on `InterviewFeedback` for the interview.
2. **Select** + **Compose**: averages per criterion, recommendation counts, and a "worth a conversation" flag
   when two scores differ by 2 or more or the panel splits between Hire and No hire (same rules as `scripts/panel.py`).
3. **Create HTML table** of the notes.
4. **Send an email (V2)** to the hiring manager *or* **Post message in a chat or channel** to them, and save the
   summary as a `.html` file in the role's folder in the HR library.
5. **Respond to a Power App or flow** (so Flow 1 finishes cleanly).

## Error handling
- Configure *run after* on a final **Scope – Catch** to post the failed run's link to the HR channel.
- Flow 2 is idempotent: it only acts on the `RemindersSent` value, so a re-run never double-nudges.

## Limits worth knowing
- Microsoft 365 licences include standard connectors only: Forms, SharePoint, Teams, Outlook and
  Office 365 Users are all standard, so no premium licence is needed.
- Daily action limit with a Microsoft 365 seeded licence is lower than with Power Automate Premium.
  An hourly nudge flow over a few hundred list items is well within it, but filter in **Get items**
  (OData) rather than looping over every item.
