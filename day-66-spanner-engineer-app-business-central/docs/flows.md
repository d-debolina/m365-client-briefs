# The four flows

All four live in one solution, use connection references and environment variables, and write errors to one place.

## 1. Sync service lines (Business Central → Dataverse)
- Trigger: *When a record is created / changed (V3)* on the Business Central connector, plus a scheduled catch-up run.
- Why the catch-up? The connector can't process *collection* notifications: more than 1,000 changes in 30 seconds and the
  flow isn't triggered at all.
- Reject rows with an empty key part.
- *List rows* on Service Line, filter on company + order no + line no, top 1.
- Found → *Update a row*. Not found → *Add a new row*. If two runs race, the alternate key stops the second insert; treat
  that error as "run the update instead".
- The *Upsert a row* action asks for the row's GUID, which you don't have here. A developer can upsert by alternate key
  with the Dataverse Web API: `PATCH spn_servicelines(spn_company='CONTOSO',spn_orderno='SO-1001',spn_lineno=10000)`.

## 2. Post submission (Dataverse → Business Central)
- Trigger: *When a row is added, modified or deleted*, change type Modified, select columns `spn_postingstatus`,
  filter `spn_postingstatus eq 'Submitted'` (use the choice value).
- Set status to **Posting** first.
- Look in Business Central for the submission ID. Already there → set **Posted**, stop.
- Create the hours and stock lines, each with the submission ID stored on it.
- Success → **Posted**. Failure → **Held** + message, and a Teams post to the office.
- Set concurrency control on the trigger to a low number while you clean up old data.

## 3. File job sheet (Dataverse → SharePoint)
- Trigger: status becomes Posted.
- Create the PDF and copy the photos to `Job Sheets/<year>/<order no>/<submission id>/`.
- File names are built from IDs, so a second run overwrites instead of adding `(1)` copies.
- Engineers don't need SharePoint permission. The flow's own connection writes the files.

## 4. Nightly reconciliation
- Compare yesterday's Posted submissions with Business Central lines by submission ID.
- Report three things to Teams: missing, posted more than once, different hours or quantity.
