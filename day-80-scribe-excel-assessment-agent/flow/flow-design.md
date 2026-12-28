# SCRIBE agent flows

Agent: Copilot Studio, **Authenticate with Microsoft** (Entra ID), published to Teams + Microsoft 365 Copilot.
Two agent flows (trigger **When an agent calls the flow**, last action **Respond to the agent**).

## Assessment Assignments list (SharePoint)
AssessmentID · UseCase · Assignee (Person) · WorkbookPath · Status (Draft / Submitted / Reopened) · LastSavedAt ·
LastSavedBy. Only the flow's service account and the assessment owners can edit it.

## Flow 1 – Get my assessment
Input: none from the chat. In the topic, pass the system variable `User.PrincipalName` (or `User.Email`).
1. *Get items* on Assessment Assignments, filter `Assignee/EMail eq '<user>'` and Status ne 'Submitted'.
2. Return AssessmentID, UseCase, Status and the questions (from a `Questions` list or a JSON file).

## Flow 2 – Save answers
Inputs: `answersJson` (from the confirmed summary), `user` (system variable, again not from chat text).
1. *Get items* filtered by Assignee = user. **Exactly one** row must match, else respond "No assessment".
2. If Status = Submitted → respond with the locked message. No Excel call at all.
3. Validate each value against the Questions list (same options as the workbook dropdowns).
4. *Run script from SharePoint library* → `SaveAnswers.ts` on WorkbookPath, with `answersJson` and the
   expected status. The script re-checks status and values and writes all-or-nothing.
5. *Update item*: LastSavedAt, LastSavedBy. If the user chose submit and readiness = 100, set Status = Submitted
   **and** write "Submitted" to cell B3 with a second script call (or a separate `LockWorkbook` script).
6. *Respond to the agent*: link, readiness, risk tier, message.

## Why the per-user check lives in the flow
The Excel connector in an agent flow runs with the flow's connection. If that is a service account with access to
every workbook, SharePoint permissions alone won't stop a cross-user write, so step 1 is the real guard. Belt and
braces: give each employee's workbook unique permissions (employee + owners), and, where your agent is
authenticated and the flow is set to run with user credentials, the user's own SharePoint access applies too.

## Limits to remember
- Run script: 1,600 calls per user per day; 120-second synchronous timeout; external calls inside scripts fail.
- ISO strict .xlsx files aren't supported by Run script: save as the standard workbook format.
- Tenants with Conditional Access **authentication context** don't support Office Scripts in Excel on the web.
