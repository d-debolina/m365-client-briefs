# Why not ten private Excel files? (one page for the client)

The brief asks for the master workbook to be split into ~10 private workbooks, one per surgeon, with two-way sync.
It can be built, but it fails in predictable ways:

| Risk | What happens with 10 files | What SCRUB does instead |
|---|---|---|
| Column-level control | Excel can't stop a surgeon editing other columns in their copy; sheet protection is easy to switch off | Surgeons can't edit the case at all; they ask, a flow checks the field |
| Two-way sync | 10 files + master = 11 sources of truth; last writer wins | One master list; changes arrive as small requests |
| Reassignment | Move rows between files without losing edits or leaving copies behind | Change the Surgeon column; the flow re-shares the item |
| Duplicates | A pasted row exists in two files | CaseID is unique in the list; look-alike slots are flagged |
| Locked files | Flow fails when a surgeon has the file open in desktop Excel | Lists have no file lock |
| Audit | Who changed what, in which copy? | Version history on the item + the request list |

Admins can keep working in their master workbook. Flow 1 imports it, so nothing changes for them.
