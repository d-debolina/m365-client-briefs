# TEMPO – triggers, tools and connections

Checked on Microsoft Learn, 26 Dec 2026. Built on the **standard harness** (generative orchestration on),
because its billing only starts after publishing and the action set is small and bounded.

## Triggers (Overview → Triggers → Add trigger)
| Trigger | Connector | Extra instructions sent with the payload |
|---|---|---|
| Recurrence, 07:30 Mon–Fri (Europe/London) | Schedule | "Run the morning review and post the daily brief." |
| When a new email arrives (V3), coordinator mailbox | Office 365 Outlook | "Link this email to a project and decide on actions." |
| When an item is created or modified, Milestones list | SharePoint | "Re-check this milestone only." |

Event triggers authenticate **only with the agent author's connection**. Make the author a dedicated
coordinator account that can see the coordinator mailbox and the project site, and nothing else.

## Tools
| Tool | Type | Group |
|---|---|---|
| Get items (Projects, Milestones) | SharePoint connector | read |
| Update item (Milestones: Status, RAG, Notes only) | SharePoint connector | auto |
| Add a to-do (V3) | Microsoft To-Do (Business) | auto |
| Post message in a chat or channel | Microsoft Teams | auto (daily brief, internal only) |
| Draft client email → approval | Agent flow: *Start and wait for an approval* (Approvals connector), then *Send an email (V2)* only if the response is Approve | approve |
| Read Airtable records (optional) | Agent flow + HTTP to the Airtable REST API, read-only token | read |

Not added on purpose: any delete action, Send an email (V2) directly, finance (accounting) connectors,
Get contacts. An agent can only misuse a tool it has.

## Airtable
The old *Airtable (Independent Publisher)* Power Platform connector is marked **deprecated** in the connector
reference. Options: read records through an agent flow with HTTP and a read-only personal access token
(scoped to one base), or index the base with the **Airtable Copilot connector (preview)** as knowledge only.
Phase 1 keeps Airtable read-only.
