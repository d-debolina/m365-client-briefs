# Day 86 · CHORUS – Coordinator, Human approval, Orchestrated specialists, Reconciled documents, Unified audit, Sourced answers

A team wants a multi-agent proof of concept in Copilot Studio: an orchestrator that coordinates specialist
agents, answers grounded in SharePoint with citations, checks for mismatched values across documents, drafts
documents from a template, asks a human before key decisions, logs every step, and lives in Microsoft Teams.
CHORUS does it with one orchestrator, three child agents (Reader, Checker, Drafter), three agent flows and a
small Python Azure Function for the deterministic checks.

> All data is fictional (Contoso / Fabrikam-style suppliers, `.example` addresses). No real companies or contracts.

## What's inside
| Path | What it is |
|---|---|
| `data/cases/CASE-100x/` | 6 supplier packs (quote, purchase order, contract, invoice as markdown) + `extracted.json` (what Reader should return) |
| `data/rules.json` | Business rules: fields that must match, 1% amount tolerance, quarterly invoice share, second approver above 150,000 |
| `data/review-memo-template.docx` | Memo template (placeholders; use content controls in the real Word template) |
| `data/audit-sample.csv` | One full review in the `chr_auditevent` audit table shape |
| `scripts/chorus_check.py` | Mismatch checker + approval routing → `out/findings.md` |
| `scripts/draft_memo.py` | Fills the template → `out/CASE-xxxx-review-memo-DRAFT.docx` |
| `azure-function/` | `POST /api/check` (Python v2 model) that wraps the checker |
| `docs/agent-instructions.md` | Orchestrator and child-agent instructions, agent flow list |
| `docs/audit-log.md` | Business audit table + what Purview audit does and doesn't capture |
| `tests/test_chorus.py` | 8 tests |
| `scripts/make_data.py`, `scripts/diagram.py` | Regenerate the data and the diagram |
| `architecture.*` | Diagram (PNG / SVG / editable DOT) |

## How to use
1. `python scripts/make_data.py` → 6 cases, rules, audit sample.
2. `python scripts/chorus_check.py` → 4 packs with findings, 2 clean (one needs two-stage approval).
3. `python scripts/draft_memo.py` → two DRAFT memos in `out/`.
4. `python -m pytest tests` → 8 passed.
5. Azure Function: copy `scripts/chorus_check.py` and `data/rules.json` into `azure-function/` (and point `RULES`
   at the local file), deploy to a Flex Consumption app, turn on App Service Authentication (Microsoft Entra ID).

Checked on Microsoft Learn on 1 Jan 2027: child and connected agents (standard harness); connecting a Microsoft
Foundry agent is **preview**; multistage and AI approvals in agent flows are **preview**; agent flows need no
Power Automate licence and can use premium connectors (billed in Copilot Credits); Purview `CopilotInteraction`
audit records don't include prompt text.
