# Written answers – template (one to two pages)

For each question: **Recommendation · Reason · Link**. Checked against Microsoft Learn in December 2026;
re-check before sending, because Copilot features change monthly.

1. **Notebook, Copilot Chat or an agent?**
   Recommendation: an Agent Builder agent, scheduled from Copilot.
   Reason: notebooks ground on the references you add and are a great manual workspace, but I found no
   way to schedule them; agent instructions hold up to 8,000 characters and agents can use email,
   Teams chats and meetings, and SharePoint files as knowledge.
   Links: Build agents in Agent Builder; Add knowledge sources in Agent Builder.

2. **Knowledge setup for the last 24 hours**
   Recommendation: "My emails" + "My Teams chats and meetings" (or up to five specific chats/meetings) +
   the project SharePoint folder. Put the time window in the scheduled prompt and require a date on every item.
   Reason: retrieval is search, not a feed, so ask for dates and an "Undated – please check" bucket.
   Note: Agent Builder can't scope email to one folder; the manifest route (Agents Toolkit) can.

3. **Scheduled prompts for a licensed user**
   Recommendation: yes – scheduled prompts work for Copilot-licensed users, including prompts to agents.
   Results appear as a Copilot chat in your history. Limit: 10 active / 50 total schedules per user.
   Watch: the older Power Automate-based scheduled prompts stop running after 31 Dec 2026 – recreate them.
   Link: Manage scheduled prompts for Microsoft Copilot.

4. **Playbook structure** – one file per gate, IDs on criteria and plays, evidence next to each criterion
   (see playbook-format.md).

5. **Verbal "sounds good"** – rule in the instructions + list of phrases that never count + "Unable to
   verify" result + plays cited by ID only. Test with the sample evidence (E3, E4).

6. **Weekly guidance** – one agent, two scheduled prompts. Track the current gate in a small
   gate-state.md file that only you edit; the agent proposes updates.

7. **Long prompts** – yes, split. Stable rules → agent instructions (≤ 8,000 characters).
   Scheduled prompts → a few lines that say *which* job to run.

8. **Teams chat archive** – usually no longer needed for the assistant, because the agent reads Teams
   chats directly. Keep it only for record-keeping; if you do, save as .docx or .pdf (formats Copilot
   indexes), not HTML.
