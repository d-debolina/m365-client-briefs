# Day 62 · INBOX – Identities, No extra licences, Bridged to AI, Outbound-signed, eXit-ready

**Five working email addresses on one Exchange Online licence, connected to an AI assistant, with the DNS done right.**
A fictional one-person real estate brokerage, **Contoso Homes** (`contoso-homes.example`), wants five addresses that
each send and receive, plus an AI assistant (ChatGPT's Outlook app in the post) that can read, draft, send and watch
for bounces. INBOX answers the question the brief really asks: *do I need five licences?* For one person with several
sending identities, usually not: one licensed user plus four shared mailboxes, with Send As, does it. This folder checks
the design, the DNS, the sending budget and the bounce handling before anything is bought.

> Everything here is fictional: people, addresses, prospects and DNS values. Use a trial tenant.

## What's inside
| Path | What it is |
|---|---|
| `data/mailboxes.csv` | 1 licensed user + 4 shared mailboxes, Send As, sign-in status, size |
| `data/dns_records.csv` | MX, SPF, autodiscover, two DKIM CNAMEs, DMARC at `p=none` (illustration values) |
| `data/prospects.csv` | 40 fictional prospects with a `consent_basis` column (8 have none) |
| `data/cadence.csv` | first touch from the segment mailbox, two follow-ups from `followup@` |
| `data/inbox_sample.json` | 6 incoming messages: 2 hard bounces, 1 soft bounce, 1 auto-reply, 1 unsubscribe, 1 real reply |
| `scripts/inbox.py` | offline checker: mailbox design, DNS, send plan (who the limits count against), bounce triage, cost options |
| `scripts/make_data.py` | regenerates the data |
| `docs/setup-exchange.ps1` | create shared mailboxes, Full Access (no auto-mapping) + Send As, sent-item copies, block sign-in, DKIM values (sample, untested) |
| `docs/chatgpt-test-plan.md` | 10 tests to run for each address *before* buying anything |
| `docs/decision.md` | shared mailboxes vs five licences, side by side |
| `out/` | `readiness-report.md`, `send-plan.csv`, `suppression-list.csv`, `cost-options.csv` |
| `tests/test_inbox.py` | 5 tests |
| `architecture.*` | diagram (PNG / SVG / editable DOT); `scripts/diagram.py` redraws it |

## How to use
1. `python scripts/inbox.py` → design and DNS clean, 87 sends for 29 prospects, 11 skipped (8 no consent, 3 suppressed),
   peak 29 recipients a day, all counted against the one licensed user
2. Break something in `data/dns_records.csv` (add a second SPF record, drop `rua=`) and run it again
3. `python -m pytest tests` → 5 passed

Standard library only. Checked on Microsoft Learn on 18 Dec 2026: shared mailboxes need no licence up to 50 GB, need a
licensed user to access them, and should have sign-in blocked; mail sent from another mailbox through permissions counts
against the **delegate's** sending limits (10,000 recipients per 24 h, 30 messages per minute); sending from
`*.onmicrosoft.com` is limited to 100 external recipients a day; Graph `Mail.Send.Shared` + Send As / Send on Behalf for
delegated sending; new custom domains use the `…n-v1.dkim.mail.microsoft` DKIM CNAME format (copy the values from
`Get-DkimSigningConfig`); Basic auth for SMTP AUTH is being retired, so use OAuth or Graph. Prices: Exchange Online
(Plan 1) $4.00 and Microsoft 365 Business Basic $7.00 per user/month, paid yearly (US list, microsoft.com, 18 Dec 2026).
