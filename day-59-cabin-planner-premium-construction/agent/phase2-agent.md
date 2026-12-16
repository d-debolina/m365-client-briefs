# Phase 2: the CABIN site-assistant agent (design only, not built in Version 1)

**Goal:** answer "what's late, what's waiting on a decision, and does it move the handover?" in Teams.

## Knowledge and tools
| Need | Source | How |
|---|---|---|
| Tasks, dates, % complete | Project Task table (Dataverse) | Dataverse tools / knowledge in Copilot Studio, read only |
| Decisions and delays | Decisions + Delays SharePoint lists | SharePoint knowledge or list tools |
| Drawings and specs | project library | SharePoint knowledge |
| "Does it move the handover?" | the schedule's float | an agent flow that runs the same forward pass as `scripts/cabin.py` |

Microsoft also offers the **Planner Agent** and a **Planner MCP Server** for users with a Microsoft 365 Copilot
licence (see the Planner service description). If the client buys Copilot, test those first before building a custom
agent. Check whether the MCP server reads **premium** plans in your tenant before you rely on it.

## Instructions (draft)
- Answer only from the plan, the Decisions list and the Delays list. If something isn't there, say so.
- Always give dates as day + month, and say which project.
- When asked about a delay, give the task's float and whether the handover date moves.
- Never change a task. Suggest the change and tag the PM.
- Owners and trades are external: the agent is for the internal team only.

## Test questions (expected answers from the sample data, 14 Jun 2027)
1. "What's overdue at Pinecrest?" → Floor framing (75%, due 11 Jun) and the window and door delivery (due 10 Jun).
2. "If the Lakeview windows arrive 8 days late, does handover move?" → No, 13 days of float before the delay.
3. "What does the owner still need to decide for Lakeview?" → Kitchen cabinet finish (by 18 Jun), exterior paint (by 9 Jul).
4. "When is Lakeview handover now?" → 22 Jul 2027, 4 working days after the plan, because of the footing inspection.
