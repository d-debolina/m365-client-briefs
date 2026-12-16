# CABIN flow specs (Power Automate)

Premium plans are stored in **Dataverse** (Project for the web engine). The Planner API in Microsoft Graph only
covers basic plans, so these flows read premium-plan tasks with the **Microsoft Dataverse** connector
(*List rows* on the **Project Task** table, `msdyn_projecttask`, filtered by project). Copy the exact column logical
names from the table's Columns page in your environment before you write filters.

Rules
- **Read only.** Never update project tasks with *Update a row*: schedule changes go through Planner itself (or the
  Project schedule APIs, which use operation sets). The PM stays the only person who edits the schedule.
- Flows live in a solution in the environment that holds the plans (usually the default environment).
- Licensing: Planner Plan 1 / Plan 3 include Power Automate use *within the context of Planner*, with Project data
  through the Dataverse connector. A standalone scheduled flow that also emails outside people may need a
  Power Automate Premium licence for the flow owner. Confirm with your licensing partner before go-live.

## F1 · Daily overdue and starting-soon reminders (07:00 weekdays)
1. Recurrence, weekdays, 07:00 site time.
2. List rows (Project Task) where finish date < today and % complete < 100 → **overdue**.
3. List rows where start date is within the next 3 working days and % complete < 100 → **starting soon**.
4. Internal assignees: post one adaptive card per person in the project channel (*Post card in a chat or channel*).
5. External trades (no Planner licence): look up the trade in the **Participants** list, send one email per trade
   with their tasks only (*Send an email (V2)* from a shared mailbox).
6. Expected output for 14 Jun 2027 with the sample data: `out/reminders-2027-06-14.md`.

## F2 · Weekly status (Monday 07:30)
1. For each project: tasks, % complete, current handover date (finish of the *Handover to owner* milestone).
2. Compare with the **Baseline handover** column in the Projects list (Plan 3 has real baselines; with Plan 1,
   store the agreed date in the list when the plan is approved).
3. Two versions: **team** (everything, posted in Teams) and **owner** (progress, handover date, next three tasks,
   owner decisions only; no change orders, no trade prices) emailed to the external participants.
4. Expected output: `out/weekly-2027-06-14.md`.

## F3 · Decision follow-up (daily)
Source: **Decisions** list in the project site (ID, Project, Decision, Owner, Needed by, Blocks task, Status).
1. Status = Open and Needed by within 5 days → email the owner (external) or Teams message (internal).
2. Needed by passed → escalate to the PM in Teams with the task it blocks.
3. When Status changes to Decided → post the decision in the channel and file the email in the project library.

## F4 · Delay log (when an item is created in the Delays list)
1. The site lead logs a delay (task, extra days, reason) in a SharePoint list from the Teams tab or phone.
2. The flow notifies the PM, who changes the duration in Planner. Planner recalculates the Timeline.
3. The list keeps the history of every delay for the owner conversation.

## Backup (weekly, Friday 18:00)
The default environment **doesn't support backup and restore** of Dataverse. So:
1. List rows for each project's tasks → *Create CSV table* → save `tasks-YYYY-MM-DD.csv` to the project library.
2. The PM also uses **Export to Excel** in Planner once a month (manual copy).
3. SharePoint libraries and lists are covered by a Microsoft Purview retention policy (and Microsoft 365 Backup if
   the client buys it). If the plans move to a dedicated production environment later, Dataverse system backups
   (7 days by default, up to 28 for managed environments) also apply.
