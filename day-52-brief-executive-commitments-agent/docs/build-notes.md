# BRIEF – build notes

## Flows (agent flows in Copilot Studio unless noted)
1. **Mail in** – trigger *When a new email arrives in a shared mailbox (V2)* on `chairman.office@…` → skip senders not in the Responsibility map → write a `brf_source` row → call the agent with the text.
   In the agent you can use an **event trigger** for the same thing; either way it runs autonomously, so it uses **maker-provided credentials** – use a dedicated service account, not a person.
2. **Transcript in** – a Graph change-notification subscription on `users/{organizerId}/onlineMeetings/getAllTranscripts`
   (app permission `OnlineMeetingTranscript.Read.All`, scope it with an application access policy) calls an Azure Function or HTTP-triggered flow,
   which downloads the `.vtt` and calls the agent. The subscription must exist **before** transcription starts, and a tenant admin can switch off Graph access to transcripts.
3. **Approval** – one Teams adaptive card per source with all proposed commitments; Approve / Edit / Reject.
4. **monday.com** – after approval, the custom connector in `connector/` (or the preview third-party monday connector) creates the item and writes the item ID back.
5. **Daily briefing** – recurrence at 07:30 local time → open, overdue, due-soon and no-date items → Teams card to the Chairman + email to the Chief of Staff. `scripts/brief.py brief` shows the content.
6. **Escalation** – recurrence: overdue > 2 days → message to the owner; > 5 days → to their `Escalate to`.

## Voice
- Chairman: the Microsoft 365 Copilot app supports voice input. If BRIEF is published to Teams and Microsoft 365 Copilot, he can ask it by voice there.
- Phone line: Teams Phone Agent can hand calls to a Copilot Studio voice agent, but only **basic voice** with **classic orchestration** (no generative orchestration) – so build a small separate "BRIEF by phone" agent with fixed topics (e.g. "What's overdue?").

## WhatsApp
The Azure Communication Services-based WhatsApp channel in Copilot Studio no longer accepts **new** connections (since 23 Oct 2026). Don't promise it; use Teams mobile, or check Microsoft Learn for a replacement before quoting.

## Data policies
Put the environment in a DLP policy where Office 365 Outlook, Teams, Dataverse, Approvals and the monday custom connector are in the same (business) group, and block everything else.
