# Licences, running costs and the next phase (for the client handover)

Checked on Microsoft Learn on 25 Dec 2026. Prices: US list, re-check before quoting.

## What the pilot needs

- **Microsoft 365** with Exchange Online and SharePoint: already in place (shared mailbox, Lists, Copilot).
- **Power Automate Premium** for the account that owns the flow. A flow with an AI Builder / prompt action is a
  *premium flow*. US list price seen: \$15 per user/month, paid yearly (pricing page copy dated Oct 2026).
- **Copilot Credits** in the flow's environment for the prompt runs. From 1 Nov 2025 new customers can't buy AI Builder
  capacity; prompts in flows use seeded/remaining AI Builder credits first, then Copilot Credits. AI Builder trials are
  discontinued.
  - Basic-tier prompt: **0.1 Copilot Credit per 1,000 tokens** (Learn rate table, \$0.001 per 1K tokens at the
    \$0.01 pay-as-you-go rate per credit).
  - Pay-as-you-go needs an Azure subscription linked to the environment with a billing policy. A prepaid pack is
    25,000 credits a month.
- A **Microsoft 365 Copilot** licence does **not** pay for prompts inside flows.
- A **Dataverse** database in the environment (prompts need one).

## Example: 40 emails a day

- ~1,500 tokens per email (prompt + email + JSON answer) → 0.15 credits per email
- 40 × 22 working days × 0.15 ≈ **132 credits a month ≈ \$1.32** on pay-as-you-go
- Plus one Power Automate Premium licence (\$15/month) for the flow owner

## Without AI (fallback)

If the enquiry arrives through a web form with fixed labels ("Name:", "Date:", "Persons:"), plain expressions can parse
it and the flow stays a **standard** flow (no premium licence, no credits). AI earns its place for free-text emails in
two languages.

## Next phase recommendations

1. Add an enquiry form on the website that sends a structured email (cuts AI cost and errors).
2. Teams message to the sales owner when Controleren = Yes.
3. Weekly view "Offerte verstuurd > 7 days" for follow-ups.
4. Move to Dataverse only if leads need relationships (customers, invoices, guides).
