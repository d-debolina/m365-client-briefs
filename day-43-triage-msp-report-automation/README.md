# Day 43 · TRIAGE – Type-match, Read, Inspect, Act, Guard, Escalate

A starter kit for an **MSP that receives automated reports by email** (backup jobs, patch status, security alerts,
licence usage) and wants each one recognised, read, checked and turned into the right ticket, plus a **Copilot Studio
agent** that uses the **same custom connector**. Built for a fictional MSP (**Northwind IT Services**) and a fictional
ticketing API (**Fabrikam Service Desk**).

> All customers, senders, hosts and numbers are fictional (`.example` domains). There is no real API behind the connector.

## What's inside
| Path | What it is |
|---|---|
| `data/report_types.json` | 4 report types: how to recognise them, how to read them, what to do |
| `data/sample_emails.json` | 12 test emails incl. a duplicate, a newsletter, a missing customer, a bad number and a prompt-injection subject |
| `data/customers.json` | 4 customer codes |
| `data/decisions.json` | Expected outcome per email (output of `triage.py`) |
| `connector/servicedesk.swagger.json` | OpenAPI 2.0 definition for the custom connector (CreateTicket with Idempotency-Key, ListOpenTickets, AddNote) |
| `scripts/triage.py` | Classify, validate, decide, idempotency key, retry policy |
| `scripts/make_sample_data.py` | (Re)creates the data |
| `docs/extraction-prompt.md` | Prompt with JSON output for PDF reports |
| `docs/flow-design.md` | Intake flow, Try/Catch exceptions, retries, logging |
| `docs/agent-instructions.md` | "Ask TRIAGE" agent with confirm-before-write |
| `docs/alm.md` | Solution, connection references, environment variables, pipelines |
| `tests/test_triage.py` | 11 tests |
| `architecture.*` | Diagram (PNG / SVG / editable DOT) |

## How to use
1. `python scripts/make_sample_data.py`
2. `python scripts/triage.py` → 5 tickets, 2 logged, 1 note, 3 exceptions, 1 duplicate skipped
3. `python -m pytest tests`
4. Import `connector/servicedesk.swagger.json` as a custom connector (point it at your own mock API), then build the flow and the agent.

Features and prices were checked on Microsoft Learn and Microsoft's pages on 4 Dec 2026; re-check them before you publish or quote.
