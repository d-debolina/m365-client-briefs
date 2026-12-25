# ROUTE flow design (pilot)

Two lists on one SharePoint site, one automated cloud flow per mailbox folder (or one flow with two triggers copied).

## Lists

**Leads** (columns in the team's own language; English in brackets)

| Column | Type | Notes |
|---|---|---|
| Klantnaam (Customer name) | Single line | Title column renamed |
| Bedrijf (Company) | Single line | |
| E-mail | Single line | indexed (used for matching) |
| Telefoon (Phone) | Single line | |
| Taal (Language) | Choice | NL, EN |
| Activiteit (Activity) | Choice | Rondvaart, Stadswandeling, Fietstour, Groepsuitje |
| Tourdatum (Tour date) | Date | indexed |
| AantalPersonen (Group size) | Number | |
| Offertebedrag (Quote amount) | Currency | |
| Status | Choice | Nieuw → Offerte verstuurd → Bevestigd (+ Geannuleerd, set by people only) |
| Controleren (Needs review) | Yes/No | set when confidence is low or no lead was found |
| GesprekIds (Conversation IDs) | Multiple lines (plain) | for people to read; matching uses the processed-emails list |
| Notities (Notes) | Multiple lines, append changes | history written by the flow |

**Verwerkte e-mails (Processed emails)**: `Title` = Internet Message ID, **Enforce unique values = Yes**, plus
`ConversationId` (single line, indexed), `LeadId` and `Uitkomst` (result). This list is the duplicate guard
and the thread-to-lead lookup.

## Flow A: incoming (Inbox of the shared mailbox)

1. Trigger **When a new email arrives in a shared mailbox (V2)**, folder Inbox. Settings → Concurrency control
   **on, degree 1**, so two emails from the same thread never race each other.
2. **Create item** in *Verwerkte e-mails* with Title = `triggerOutputs()?['body/internetMessageId']`.
   Configure the next step's **run after** = *has failed*: if the create fails because the value already exists,
   **Terminate (Succeeded)** with the message "already processed". This is the idempotency step: re-runs and
   duplicate deliveries stop here.
3. **Html to text** on the body.
4. **Run a prompt** → `ROUTE – extract enquiry`, input `EmailText`.
5. **Switch** on `intent`:
   - `not_an_enquiry` → update the processed-email item with Uitkomst = ignored, stop.
   - otherwise continue.
6. Find the lead: **Get items** on *Verwerkte e-mails* with filter
   `ConversationId eq '<conversationId>' and LeadId ne null`, top count 1 → that gives the LeadId.
   If nothing comes back, **Get items** on Leads with `E-mail eq '<email>' and Tourdatum eq '<date>'`, top count 1.
   (Multi-line columns can't be filtered, which is why the thread lookup lives in the processed-emails list.)
7. Create or update (same rules as `scripts/route.py`):
   - `new_enquiry` without match → **Create item**, Status = Nieuw.
   - `proposal_sent` → Status = Offerte verstuurd **only if the current status is Nieuw**, set the amount.
   - `booking_confirmed` → Status = Bevestigd.
   - `change_request` → update group size / date and append a note.
   - Always append the conversation ID and set Controleren = Yes if `confidence < 0.75` or no lead was found.
8. Update the processed-email item with LeadId and Uitkomst.

## Flow B: outgoing proposals (Sent Items of the shared mailbox)

Same steps, trigger on folder **Sent Items**. Important: when people send *from* a shared mailbox, Exchange saves the copy
in the sender's own Sent Items by default. An admin runs once:

```powershell
Set-Mailbox bookings@contosotours.example -MessageCopyForSentAsEnabled $true
Set-Mailbox bookings@contosotours.example -MessageCopyForSendOnBehalfEnabled $true
```

Without that, Flow B never sees the proposals.

## Error handling

- Scope "Try" around steps 3–8, scope "Catch" (run after failed/timed out) posts the email subject and run link to the
  owner in Teams and sets Uitkomst = error, so the email can be re-run safely after a fix (step 2 lets it through
  only if you delete that one processed-email item first, on purpose).
- Read tokens used for cost tracking:
  `outputs('Run_a_prompt')?['body/responsev2/predictionOutput/promptTokens']` and `.../completionTokens`.

## Pilot rules from the brief

Fictional emails only, a test mailbox, no live customer mailbox and no new paid subscriptions without agreement.
