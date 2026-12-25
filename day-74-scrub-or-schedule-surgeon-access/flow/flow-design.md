# SCRUB: lists, permissions and three flows

Standard connectors only (SharePoint, Excel Online (Business), Office 365 Outlook, Teams): no premium licence.

## Site and lists

One SharePoint site **OR Scheduling** (private). Site members = the two admins only. Surgeons and the anesthesiologist
are **not** site members; they get access item by item.

**OR Cases** (the master)

| Column | Type | Owned by |
|---|---|---|
| CaseID (Title) | Single line, **Enforce unique values** | admins / import |
| Date, StartTime, Theatre, Procedure, PatientRef | Date, text, choice | admins / import |
| Surgeon | Person | admins / import |
| Status | Choice: Scheduled, Cancelled | admins / import |
| DurationMin | Number | **surgeon** (via request) |
| SuggestedArrival | Single line (HH:MM) | **surgeon** (via request) |
| ConfirmedArrival | Single line (HH:MM) | **anesthesiologist** (via request) |
| Flag | Single line | flows |

PatientRef is a pseudonymous code, not a name. Keep identifiable patient data in the hospital system; the schedule
only needs the reference.

**Case updates** (requests): CaseID, Field (choice: DurationMin, SuggestedArrival, ConfirmedArrival), NewValue,
Result, Reason. List settings → Advanced settings → Item-level permissions: **Read items that were created by the
user** and **Create items and edit items that were created by the user**. Surgeons and the anesthesiologist get
**Contribute** on this list only.

## Why requests instead of editing the case directly

SharePoint permissions work per item, not per column. If a surgeon could edit the case item, they could edit every
column of it. So surgeons get **Read** on their own case items and write through *Case updates*; a flow running with
the service account checks who asked and which field, then writes to the master. That gives field-level control with
plain Lists.

## Flow 1: Import from the master workbook (admins)

Trigger: **For a selected file** or **Recurrence** (every 30 min, working hours).

1. **List rows present in a table** (Excel Online (Business)) on the admins' workbook, table `ORSchedule`.
   Turn on pagination if there are more than 256 rows.
2. For each row: **Get items** on OR Cases with `Title eq '<CaseID>'`.
   - none → check the slot (Date + Theatre + StartTime + PatientRef). If a different CaseID already holds it, set
     Flag and notify admins. Otherwise **Create item**, then **Stop sharing an item or a file** (breaks inheritance and
     leaves owners) and **Grant access to an item or a folder** → surgeon + Anesthesia group, role *Visitors* (read).
   - found → **Update item** with the admin-owned columns only. If Surgeon changed → **Stop sharing** + **Grant
     access** to the new surgeon. If Status = Cancelled → keep the item.
3. CaseIDs in OR Cases but not in the workbook → Flag "not in latest import". Never delete.

The service account that owns the SharePoint connection must be an owner of the list (needed for grant/stop sharing).

## Flow 2: Apply a case update (surgeon / anesthesiologist)

Trigger: **When an item is created** on Case updates. Concurrency 1.

1. **Get items** OR Cases by CaseID. Not found / Cancelled → Result = Rejected.
2. Role check: the request's *Created By* email must equal the case Surgeon for DurationMin / SuggestedArrival, or be in
   the Anesthesia group list for ConfirmedArrival. Admins may change any field.
3. Value check: duration 15–720 minutes; times HH:MM and before StartTime.
4. **Update item** on OR Cases (only that column). Result = Applied, or Rejected with a reason.
5. Teams message to the requester with the result; if ConfirmedArrival changes, notify the surgeon.

## Flow 3: Daily surgeon digest (optional)

Recurrence 17:00: for each surgeon, **Get items** where Surgeon = them and Date = tomorrow, send one email with a link to
the "My cases" view. Surgeons who like Excel can use **Export to Excel** on that view; they still only see their
own items.

## Limits to remember

- Unique permissions: supported up to 50,000 per list, **5,000 recommended**. One scope per case: archive past months
  to a yearly list to stay well below.
- "Grant access to an item or a folder" doesn't support external users.
- Excel connector: the workbook must hold the data in a **table**, and the file is locked while someone edits it in
  the desktop app. That's one more reason not to sync back into ten workbooks.
