# INBOX: AI assistant test plan (run before buying anything beyond the trial)

The brief asked to confirm feasibility *before* purchases. Run every row for **each** of the five addresses and
tick it off. Use fictional test recipients you control.

| # | Test | Pass when | Notes |
|---|---|---|---|
| 1 | Read the latest 5 messages in the mailbox | Assistant lists them with the right mailbox address | For a shared mailbox, give the exact address in the request |
| 2 | Search by sender | Finds the test message | |
| 3 | Draft a reply | Draft visible in Outlook on the web | Check which mailbox's Drafts folder it lands in |
| 4 | Send a plain-text email **as** the shared address | Recipient sees the shared address in From, no "on behalf of" | Needs Send As, not only Full Access |
| 5 | Sent copy | Copy in the shared mailbox's Sent Items | `MessageCopyForSentAsEnabled` |
| 6 | Read an attachment in a shared mailbox | Expect a **fail** today | Known limitation of the Outlook app in ChatGPT for shared / delegated mailboxes (checked 18 Dec 2026) |
| 7 | Detect a bounce | NDR found in `followup@` and the address named | Compare with `scripts/inbox.py` triage |
| 8 | Same request from a scheduled task | Runs without a new sign-in prompt | Scheduled tasks can need different authorisation; test, don't assume |
| 9 | Admin consent | Entra admin approved the app's Microsoft permissions once | Approval is all-or-nothing for the request; review the list first |
| 10 | Kill switch | Revoking the app's consent stops access | Entra admin centre → Enterprise apps |

If rows 1–5 and 8 pass for the shared addresses, option A (1 licence + 4 shared mailboxes) is enough.
If they only pass for licensed mailboxes, the fallback is option B (5 × Exchange Online Plan 1).
