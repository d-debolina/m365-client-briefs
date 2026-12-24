# RELAY flow design (Power Automate, standard connectors)

A **copy** of the live forwarding flow, rebuilt as an instant flow. The live flow is never opened or edited.

## Inputs (manual trigger)
| Input | Example | Why |
|---|---|---|
| `WindowStartUtc` | `2027-02-01T06:40:00Z` | first message the live flow missed (from its run history) |
| `WindowEndUtc` | `2027-02-04T09:15:00Z` | first message the live flow handled again |
| `ForwardTo` | `intake@processing.example` | same address the live flow uses |
| `TestMode` | `Yes` | Yes = send ONE message to `TestTo` and stop |
| `TestTo` | your own address | |
| `DailyCap` | `4000` | max forwards per run; leaves room for the live flow and people |

## Steps
1. **Initialize variables**: `Day` = date of `WindowEndUtc` minus 1 second; `Sent` = 0.
2. **Do until** `Day` < date of `WindowStartUtc` OR `Sent` ≥ `DailyCap` (set the loop limit to the number of days + 1).
   1. **Get emails (V3)**: Folder `Inbox`, Original Mailbox Address = the shared mailbox, Top `1000`,
      Search Query `received>=MM/DD/YYYY AND received<=MM/DD/YYYY` for the day before and the day after `Day`
      (search dates aren't UTC, so ask for a wider range and trim exactly in the next step).
   2. **Filter array** (one action, no loop): keep items where
      `receivedDateTime` is on `Day` (UTC) **and** inside the window **and** `categories` doesn't contain `RELAY-Sent`.
   3. **Sort** newest first: `sort(body('Filter_array'), 'receivedDateTime')` then `reverse(...)` in a Compose.
   4. **Apply to each** (Settings → Concurrency control **On, degree 1**):
      1. **Condition**: `TestMode` is Yes and `Sent` ≥ 1 → **Terminate (Succeeded)**.
      2. **Forward an email (V2)**: Message Id = item `id`, Original Mailbox Address = shared mailbox,
         To = `if(TestMode, TestTo, ForwardTo)`. The forward happens server-side, so attachments go with it.
      3. **Assign an Outlook category** `RELAY-Sent` (same mailbox). This is what makes a re-run safe.
      4. **Increment** `Sent`; **Delay** 3 seconds.
   5. **Decrement** `Day` by one day.
3. **Compose** a summary (days done, `Sent`) and **post it to yourself** in Teams or email.

## Before the bulk run
- Create the `RELAY-Sent` category in the shared mailbox (Outlook on the web → Categories).
- Check the live flow's forwarding rule for anything extra it does (subject prefix, comment). Copy it exactly.
- Ask the receiving side whether they de-duplicate on Internet message ID. If yes, say so in the runbook.
- Check with the Exchange admin that automatic external forwarding is allowed for this mailbox
  (outbound spam policy / remote domain), as it is for the live flow.

## Why these choices
- **Day by day, newest first:** what the client asked for, and it keeps each search below the 1,000-result cap of mailbox search.
- **Search Query, not the From/Subject filters:** those filters only look at the first 250 emails in the folder.
- **Category + filter, not a list lookup per message:** one action per message to mark it, zero to check it.
- **Concurrency 1 + 3 s delay:** about 20 forwards a minute, under the 30 messages a minute per mailbox.
- **Daily cap:** sends via delegated access count against the **connection account's** 10,000 recipients per rolling 24 h.
- **Action budget:** about 4 actions per message. 8,200 messages ≈ 33,000 actions. Check the account's daily
  Power Platform request limit before the run and split across days if needed (see the post).
