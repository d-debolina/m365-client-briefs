# CHASE build notes (40-hour sprint)

Features, limits and billing checked on Microsoft Learn on 14 Dec 2026. Re-check before you build.

## Day plan (about 8 hours a day)
| Day | Work | Output |
|---|---|---|
| 1 | Shadow the desk, fill `data/opportunities.csv`, run `chase.py score`, agree the top 3 with the client | Ranked list, signed-off scope |
| 2 | Test tenant + test shared mailbox seeded with fictional emails; SharePoint lists; prompt tested on sample PDFs | Lists, prompt, sample mailbox |
| 3 | Agent flow 1 "Log documents" (email trigger) + exception cards in Teams | Documents logged, duplicates skipped |
| 4 | Agent flow 2 "Daily chase" (recurrence, drafts only) + flow 3 "Draft confirmation" (Word template) + chat agent | Drafts, confirmations, Teams agent |
| 5 | Tests against the golden set, solution export, handover pack, walkthrough call | Managed solution + `docs/handover.md` |

## Test without confidential mail
- Build in a separate environment with a separate shared mailbox (for example `trade-ops-test@`). Seed it by sending the
  fictional emails in `data/mailbox.json` from a test account. No access to the real mailbox until the client authorises it.
- `chase.py classify` is the expected result (golden set). Compare the flow's log list with `out/events.json`.

## SharePoint lists
- **Trades**: TradeId (unique), Commodity, QuantityMT, Incoterm, Payment, Seller, Buyer, CounterpartyEmail, LaycanStart, LaycanEnd, Vessel, Status.
- **Trade documents**: Title = `TradeId-DocType` (enforce unique values → duplicates fail safely), TradeId, DocType, ReceivedOn, SourceEmailId, FileLink.
- **Document rules**: the rows of `data/doc_rules.csv`. Operations edit this list, not the flow.
- **CHASE log**: one row per email with the action taken (log-documents, duplicate, ignore, hold-for-human, route-amendment).

## Agent flow 1: Log documents
1. Trigger: Office 365 Outlook **When a new email arrives in a shared mailbox (V2)**; set **Include Attachments = Yes**
   (default is No, which gives null content). `.eml`, `.msg` and `.ics` attachments aren't returned by the trigger.
2. Condition: risk words → post to finance channel, log `hold-for-human`, stop.
3. For each PDF attachment: save to the Trade documents library first, then run the prompt (`prompts/extract-trade-email.md`).
4. Look up the trade (Trade ID, or vessel + sender must both match). Low confidence → Teams card to operations.
5. Create the `TradeId-DocType` row; a duplicate fails on the unique column → log `duplicate`.
- Billing: each trigger execution and each action counts as an agent flow action (13 Copilot Credits per 100 actions);
  the prompt is billed per 1,000 tokens or per page (standard: 1.5 credits). Autonomous runs are billed even for users
  with Microsoft 365 Copilot licences.

## Agent flow 2: Daily chase (recurrence 07:00)
- Build the checklist (same rules as `chase.py checklist`), group overdue seller documents per counterparty,
  **Draft an email message** in the shared mailbox (never Send). Post a summary card to the ops channel.

## Agent flow 3: Draft confirmation
- Word Online (Business) **Populate a Microsoft Word template** (premium connector; allowed in agent flows) using plain
  text content controls; convert to PDF only after a trader approves.

## Handover (the client's must-have)
- Everything in one **solution**: agent, agent flows, prompt, connection references, environment variables (mailbox address,
  site URL, channel IDs). Export managed for test/prod, keep the unmanaged copy in source control.
- Connections owned by a service account, not by the freelancer. Remove the freelancer's access at the end.
- `docs/handover.md` (template in this folder): what each part does, how to change a rule, how to add a document type,
  what to check when a flow fails, who owns what.
