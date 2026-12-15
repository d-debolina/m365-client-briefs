# NOTARY build notes

Fictional practice: `contoso-law.example`. Build and test with fictional data only, in a trial tenant first.

## 1. Lists (one SharePoint site, private to the lawyer)
**Desk** (the single source of truth)

| Column | Type | Notes |
|---|---|---|
| Title | Text | Short description |
| ItemType | Choice | New request · Call back · Follow-up · Missing documents · Documents received · Offer sent · Deadline · Client reply · To invoice · Matter task · Review |
| Channel | Choice | email · marketplace · phone · web · dictation |
| ClientRef | Text (or lookup to Clients) | `C-1001` style, no names in automations |
| Due | Date | Weekends moved to Monday |
| Status | Choice | Open · Waiting · Done · Cancelled |
| WaitingOn | Choice | Client · Counterparty · Court · Me |
| LastContact | Date | Updated by the flow when a client email arrives |
| DoneDate | Date | Set when Status → Done |
| Invoiced | Choice | No · Yes (only for Done items) |
| SourceMessageId | Text, **indexed, enforce unique values** | Internet message ID. Second line of defence against duplicates |
| Mailbox | Text | Which authorised mailbox it came from |
| RuleId | Text | Which intake rule matched |
| Notes | Multi-line text | Dictated note or email preview (first 255 characters) |

Views (= the dashboard): **Today** (Due ≤ today and Status ≠ Done), **Waiting** (Status = Waiting, sorted by LastContact),
**To invoice** (Status = Done and Invoiced = No), **Check me** (ItemType = Review), **Deadlines** (ItemType = Deadline).
Add the list as a tab in a private Teams chat or channel for Windows; use the Lists app on iPhone.

**Intake rules** (`data/intake_rules.csv`) and **Clients** (`data/known_clients.csv`) are lists too, so the lawyer can
add a new marketplace sender without anyone editing a flow.

## 2. Flows (all standard connectors)
1. **Intake – <mailbox>** (one copy per authorised mailbox; shared mailbox trigger *When a new email arrives in a shared
   mailbox (V2)* or *When a new email arrives (V3)* for the lawyer's own mailbox).
   Trigger condition skips the lawyer's own sent replies. Steps: get rules (sorted by priority) → first match →
   *ignore* or *Create item* in Desk. Before creating: *Get items* where `SourceMessageId eq '<id>'`; if found, stop.
   If the sender is a known client, update `LastContact` on that client's Waiting items.
2. **Reminders** (recurrence 07:30 local time, weekdays): reads Desk, builds the digest (same logic as `notary.py digest`),
   sends it to the lawyer by Outlook and posts it to Teams, and adds today's calendar events from the lawyer's calendar.
3. **Status helper** (when an item is modified): Status → Done sets DoneDate and, for billable types, `Invoiced = No`.
4. **Calendar** (optional): a Deadline item creates an all-day Outlook event with a reminder 3 working days before.

## 3. Phone
- Most VoIP providers email missed calls and voicemails. Send those to the office mailbox and rules R05/R06 do the rest.
- Teams Phone call records via Microsoft Graph need the **CallRecords.Read.All application permission** (admin consent,
  organisation-wide, no delegated option). That is far more access than a solo practice needs, so NOTARY doesn't use it.

## 4. Confidentiality guard-rails
- Protected corporate-client accounts are **never connected**. Rule R01 only catches mail forwarded by mistake.
- A Power Platform **data policy** on the environment allows only SharePoint, Office 365 Outlook, Office 365 Users and
  Teams in the Business group and blocks everything else (including HTTP).
- Flows store only the subject, sender and a 255-character preview. Attachments stay in Outlook.
- No AI on email bodies. The optional dictation prompt (premium) sees only the note and client display names.

## 5. Test plan
Run `python scripts/notary.py all` first: the expected results (10 created, 2 duplicates, 2 ignored; 10/10 dictation
phrases; 4 overdue, 2 to invoice) are what the real flows should produce with the same fictional emails.
