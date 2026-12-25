# Day 73 · ROUTE – Read, Organise, Update, Track, Exclude duplicates

A paid-pilot pattern for a small tour company: customer enquiries arrive in a shared Outlook mailbox in two languages,
an AI prompt in Power Automate pulls out the details as JSON, and Microsoft Lists gets **one lead per customer journey**:
created on the enquiry, moved to *proposal sent* when the team replies, moved to *confirmed* when the customer says yes,
and never duplicated when the same email is processed twice.

> Everything here is fictional: Contoso Tours, customers and addresses (example.com). Field names are in the team's
> own language (Dutch in this demo) with English explanations.

## What's inside
| Path | What it is |
|---|---|
| `data/emails/` | 7 test emails as trigger-shaped JSON: EN and NL enquiries, a proposal from Sent Items, a confirmation, the same confirmation again, a change in a new thread, a newsletter |
| `data/prompt-outputs.json` | Example outputs in the JSON shape the prompt must return |
| `prompt/extract-enquiry.md` | Prompt text, JSON format and how to test it for free in the prompt builder |
| `flow/flow-design.md` | Two lists, Flow A (Inbox) and Flow B (Sent Items), step by step, incl. the duplicate guard |
| `docs/licences-and-next-phase.md` | Licences, a running-cost example, the no-AI fallback and next-phase ideas |
| `scripts/route.py` | Teaching model of the same rules → `out/leads.csv`, `out/run-log.md` |
| `scripts/make_data.py` | Regenerates the test data |
| `tests/test_route.py` | 6 tests (journey, duplicate, new-thread match, status never goes backwards, newsletter ignored) |
| `architecture.*` | Diagram (PNG / SVG / editable DOT); `scripts/diagram.py` redraws it |

## How to use
1. `python scripts/route.py` → 2 leads, the confirmation re-run is skipped, the Dutch change is matched on email + date.
2. `python -m pytest tests` → 6 passed.
3. In a trial tenant: create the two lists from `flow/flow-design.md`, build and test the prompt in the prompt builder
   with the emails from `data/emails/`, then build Flow A and Flow B against a test shared mailbox.

Checked on Microsoft Learn on 25 Dec 2026: a flow with an AI Builder/prompt action is a premium flow; since 1 Nov 2025
new customers run prompts on Copilot Credits (AI Builder trials discontinued); basic-tier prompts cost 0.1 Copilot
Credit per 1,000 tokens; testing in the prompt builder is free; prompt models moved to new tier models in December 2026
with tier pricing unchanged; sent mail from a shared mailbox lands in the sender's Sent Items unless
`MessageCopyForSentAsEnabled` is set.
