# CHORUS audit log

Two layers, because they answer different questions.

## 1. Business audit trail (Dataverse table `chr_auditevent`)

Written by every agent flow, so each step of a review can be replayed in order.

| Column | Type | Example |
|---|---|---|
| `chr_caseid` | Text | CASE-1002 |
| `chr_step` | Choice | read · check · draft · approval-sent · approval-decided |
| `chr_actor` | Text | CHORUS / Checker / alex.morgan@contoso.example |
| `chr_detail` | Multiline text (JSON) | `{"findings": 2, "route": "return-to-owner"}` |
| `chr_conversationid` | Text | conversation ID from `System.Conversation.Id`, to join with transcripts |
| `chr_outcome` | Choice | success · failure · approved · rejected |
| Created on | System | set by Dataverse |

Give makers and the flows' connection account **create** rights only (no update or delete) on this table,
and turn on Dataverse auditing for it, so a row can't be quietly changed later.

`data/audit-sample.csv` shows one full review in this shape.

## 2. Platform audit (Microsoft Purview)

- Copilot and agent interactions create `CopilotInteraction` audit records automatically (who, when, which
  agent, which files were accessed). They do **not** contain the prompt text or the full reply.
- Copilot Studio conversation transcripts are stored in Dataverse (`ConversationTranscript`) for the
  environment's retention period.
- Search in the Purview portal → **Audit**. You need at least the Audit Reader role.

Use layer 1 for "what did CHORUS decide on this case?", layer 2 for "who used the agent and what did it read?".
