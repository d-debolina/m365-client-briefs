# LOBBY pilot concept: supplier PDFs → tracked, approved, filed

*The one-page concept the client asked for before the build. Fictional names throughout.*

## Process steps
1. A supplier emails a PDF to the shared mailbox `purchasing@contoso-hotel.example`.
2. Flow **LOBBY-1 Intake** saves the PDF to the `Purchase Requests/Incoming` library and creates a row in the
   **Purchase Requests** list (status *New*). Emails without a PDF, or from an unknown sender, get status
   *Needs review* and go to the purchasing desk instead of an approver.
3. The flow looks up the supplier's department and sends an approval (PDF attached) to that department's approver.
   Above the department threshold a second approver (the general manager) follows.
4. **Approved:** the flow writes the reference number (`PR-2027-00042`, built from the list item ID), renames and
   moves the PDF to `Approved/<year>/<month>/<supplier>/`, links it on the list row and sends the approved copy back
   to the purchasing desk. **Rejected:** status *Rejected*, comment kept, file moved to `Rejected/`.
5. A weekly digest lists anything still *New* or *Needs review* after 3 days.

## Data fields (Purchase Requests list)
| Column | Type | Notes |
|---|---|---|
| Title | Single line | Email subject |
| Supplier | Lookup → Suppliers | Empty when unknown |
| Department | Choice | From the supplier |
| Amount | Currency | Typed by the approver or purchasing desk (no AI extraction in the pilot) |
| Status | Choice | New · Needs review · Pending approval · Approved · Rejected |
| Reference | Single line | Written only on approval; indexed, unique |
| MessageId | Single line | `InternetMessageId`, indexed: the duplicate guard |
| Document | Hyperlink | Link to the filed PDF |
| ApprovedBy / ApprovedOn / Comments | Person / Date / Multi-line | From the approval outcome |

Supporting lists: **Suppliers** (name, email domain, department) and **Approvers** (department, approver,
second approver, threshold). Approvers live in a list, not in the flow, so a change of staff isn't a flow edit.

## Interfaces and licences
- Office 365 Outlook (shared mailbox trigger), SharePoint, Approvals, Microsoft Teams, Office 365 Users:
  all **standard** connectors, so the pilot runs on the hotel's existing Microsoft 365 licences.
- Run the flows under a dedicated service account with access to the shared mailbox, not a person's account.

## Open questions for the client
1. Who sends the approved copy onward (back to the supplier, to accounting, or both)?
2. Is the amount on the PDF needed in the list from day one? (If yes: AI Builder or a prompt, which needs credits.)
3. Reservation figures (topic 2): does the reservation system offer an API or a scheduled export on the hotel's plan?
   An HTTP call from Power Automate is a **premium** connector.
4. Events briefing (topic 3): which channel, what time, and should private event names be shortened?
