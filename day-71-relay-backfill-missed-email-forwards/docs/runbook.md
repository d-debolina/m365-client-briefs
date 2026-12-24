# RELAY run sheet (print it, tick it)

**Before**
- [ ] Live flow is ON and untouched. Note the time of its first successful run after the outage → `WindowEndUtc`.
- [ ] Note the time of its last successful run before the outage → `WindowStartUtc`. Both in **UTC**.
- [ ] Count: search the shared mailbox for the window in Outlook on the web. Write the number here: ______
- [ ] `RELAY-Sent` category exists in the shared mailbox.
- [ ] Connection account has Full Access + Send As (or Send on Behalf) on the shared mailbox, same as the live flow.
- [ ] Daily cap set (default 4,000). Expected run-days = count ÷ cap = ______

**Test**
- [ ] Run with `TestMode = Yes`. One message arrives in your own inbox, with attachments, looking like the live flow's.
- [ ] That message now has the `RELAY-Sent` category.
- [ ] Run test mode again: nothing is sent (the tagged message is skipped, the next one goes to you). ✔ idempotent.

**Bulk**
- [ ] Run with `TestMode = No`. Watch the first 50 in the run history, then leave it.
- [ ] If it stops (cap, throttling, timeout): just run it again. Tagged messages are skipped.

**After**
- [ ] Search the window again for messages **without** the category. Should be 0.
- [ ] Ask the receiving side for their count for the window.
- [ ] Turn the RELAY flow off. Keep it (and this sheet) for next time.
