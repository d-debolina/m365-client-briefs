# Day 52 · BRIEF – Briefings, Responsibilities, Intake, Escalations, Follow-ups

An **executive commitments assistant** for a chairman's office, built on Copilot Studio, Power Automate and Dataverse:
emails and Teams meeting transcripts go in, the agent pulls out who promised what by when (and what was decided),
skips duplicates, asks the Chief of Staff to approve, then tracks the commitment in Dataverse and monday.com and
sends a daily briefing. Built for a fictional company on `contoso-group.example`.

> Everything here is fictional: company, people, emails, meetings and board IDs.

## What's inside
| Path | What it is |
|---|---|
| `data/people.csv` | Responsibility map: 8 people, departments, topics, who to escalate to |
| `data/emails.json` | 8 sample emails to the office mailbox (incl. a forwarded duplicate, a newsletter, a commitment with no date) |
| `data/transcripts/*.vtt` | A weekly leadership meeting transcript in Teams' WebVTT format |
| `data/commitments_existing.csv` | 3 commitments already in the tracker |
| `prompts/extract-commitments.md` | The prompt tool text and JSON output schema |
| `agent/instructions.md` | Agent instructions (trigger handling + chat) |
| `dataverse/schema.md` | Tables, autonumber, security roles, auditing |
| `connector/monday-openapi.yaml` | Minimal custom connector for monday.com's GraphQL `create_item` |
| `docs/build-notes.md` | Flows, transcript subscription, voice and WhatsApp notes, DLP |
| `scripts/brief.py` | Offline stand-in for the agent: `extract` and `brief` |
| `out/` | Generated `commitments.json`, `monday-items.json`, `daily-briefing.md` |
| `tests/test_brief.py` | 8 tests |
| `architecture.*` | Diagram (PNG / SVG / editable DOT); `scripts/diagram.py` redraws it |

## How to use
1. `python scripts/brief.py extract` → 9 commitments, 3 decisions, 3 duplicates skipped, 1 email ignored.
2. `python scripts/brief.py brief --today 2027-02-03` → `out/daily-briefing.md` (2 overdue, 4 due soon, 1 without a date).
3. `python -m pytest tests` → 8 passed.
4. In a trial tenant: create the tables from `dataverse/schema.md`, import `people.csv`, add the prompt from `prompts/`,
   build the agent with `agent/instructions.md`, then add the flows described in `docs/build-notes.md`.

The rule-based extraction in `brief.py` is a stand-in so you can test owner mapping, duplicates and the briefing
without spending Copilot Credits; the real build uses the prompt tool. The connector and flows are untested samples.
Features, preview status and billing were checked on Microsoft Learn on 11 Dec 2026 (autonomous triggers on the
Microsoft Copilot harness are preview; Teams Phone voice agents need classic orchestration; the ACS-based WhatsApp
channel takes no new connections since 23 Oct 2026; the monday.com connectors in the catalogue are third-party previews).
