# VETTED · Power Automate flows (all standard connectors)

## 1. Intake – new application (automated)
Trigger: **Microsoft Forms → When a new response is submitted** (form shared with *Anyone can respond*).
1. Get response details.
2. Create item in **Employees** with Status = Applicant.
3. Create folder `Employee Files/<ID>/Vetting|Contract|Training`.
4. Send the applicant an email with a **SharePoint "Request files" link** for their folder.
   Forms can't take file uploads from people outside your organisation, so documents come in through the request link.
5. Post an adaptive card to the HR channel: "New applicant: <name>, <role>".

## 2. Verify a document (instant, from the app)
Input: file id, decision (Verified / Rejected), comment.
1. Update file properties: Verification, VerifiedBy, VerifiedOn.
2. If Rejected: email the employee with the comment and a fresh request-files link.
3. Run flow 3 for that one employee (child flow) so the register updates at once.

## 3. Daily compliance check (scheduled, 06:00 local time)
1. **Get items** from Requirements and from Employees with Status `eq 'Onboarding' or Status eq 'Active'`.
2. **Get files (properties only)** from Employee Files where `Verification ne 'Rejected'`.
3. For each employee × requirement: pick the newest file of that DocType, then apply the rules in `scripts/vetted.py`:
   Missing → Pending review → Expired (Expiry < today) → Expiring (Expiry within RemindDays) → Valid.
4. Upsert the **Compliance Register** row (match on Title).
5. Set `ClearedToWork` = no blocking requirement is Missing, Expired or Pending review.
6. If ClearedToWork changed from Yes to No: **post an urgent card to the rota coordinator** ("Do not roster <name> from <date>").
7. Collect Expiring/Expired rows per Manager and send **one digest email per manager** (not one per document). Set LastAlerted so the same item isn't re-sent more than once a week.

Tips
- Use `convertTimeZone(utcNow(),'UTC','GMT Standard Time','yyyy-MM-dd')` (or your own zone) for "today", not raw `utcNow()`.
- Turn on **concurrency control** = 1 on the Apply to each that writes the register, to avoid duplicate rows.
- Keep a `RunLog` list (start, end, rows changed, errors) so you can prove the check ran every day.

## 4. Onboarding checklist (automated)
Trigger: Employees item modified, Status changed to Onboarding.
Create Planner tasks (or a checklist in the Compliance Register) for every requirement of the role, assigned to the HR officer.
