# Day 75 · TEMPO – Triggers, Escalations, Milestones, Permissions, Oversight

An autonomous AI project coordinator for a small leadership-development team on Microsoft 365. A Copilot Studio
agent wakes up on its own (07:30 every working day, a new email in the coordinator mailbox, a change in the
Milestones list), finds overdue and at-risk milestones, reads client emails, and then sorts every action into
**auto** (To Do tasks, RAG status, internal brief), **approve** (anything that reaches a client or supplier) or
**never** (finance, contracts, deletes, sharing contact data). Instructions found inside emails are treated as data.

> Everything here is fictional: projects, people, Contoso-style companies and the `.example` domain.

## What's inside
| Path | What it is |
|---|---|
| `data/projects.csv` | 6 projects with lead, client contact, delivery date and RAG |
| `data/milestones.csv` | 14 milestones: done, overdue, due soon, waiting on client or supplier |
| `data/inbox.json` | 7 emails: a delivery, a reschedule, two questions, an invoice change, a newsletter, a prompt-injection attempt |
| `data/action-policy.json` | The three action groups and the thresholds (3 days, 5 days, 48 h) |
| `agent/instructions.md` | Agent instructions to paste into Copilot Studio |
| `agent/triggers-and-tools.md` | Triggers, tools, connections and the Airtable options |
| `docs/boundaries.md` | One page for the client on what "autonomous within boundaries" means |
| `scripts/tempo.py` | Teaching model of one morning run → `out/daily-brief.md`, `out/actions.csv` |
| `scripts/make_data.py` | Regenerates the data |
| `tests/test_tempo.py` | 6 tests (client emails need approval, never-list blocked and escalated, injected instructions ignored, no chase after a reply, overdue turns Red, no double actions + deny by default) |
| `architecture.*` | Diagram (PNG / SVG / editable DOT); `scripts/diagram.py` redraws it |

## How to use
1. `python scripts/tempo.py` → 16 actions done, 4 waiting for approval, 2 blocked.
2. `python -m pytest tests` → 6 passed.
3. In a trial tenant: create the Projects and Milestones lists from the CSVs, a coordinator mailbox, then the agent
   with the instructions, triggers and tools in `agent/`. Test each trigger with a previous event before publishing.

Checked on Microsoft Learn on 26 Dec 2026: event triggers need generative orchestration and authenticate only with
the agent author's connection; Copilot Credit rates (agent action 5, generative answer 2, agent flow actions 13 per
100); autonomous runs are billed even when users have Microsoft 365 Copilot; multistage/AI approvals in agent flows
are preview (this build uses the standard Approvals connector); the Airtable Power Platform connector is deprecated
and the Airtable Copilot connector is preview.
