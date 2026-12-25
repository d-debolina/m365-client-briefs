# Day 74 · SCRUB – Split by surgeon, Control access, Restrict edits, Update the master, Block duplicates

An operating-room schedule where ten surgeons each see **only their own cases** and can change **only two fields**
(duration and suggested arrival time), the anesthesiologist confirms arrival times, admins keep full control of the
master, and re-imports, cancellations and reassignments never create duplicates. Built on one SharePoint list with
item-level permissions and standard Power Automate connectors, instead of ten private Excel copies that sync back.

> Everything here is fictional: surgeons, procedures, the `.example` domain and the pseudonymous patient references.
> No real patient data belongs in a demo, and a real schedule should carry references, not names.

## What's inside
| Path | What it is |
|---|---|
| `data/master-import-1.csv` | 27 cases over three days and three theatres (the admins' first export) |
| `data/master-import-2.csv` | Second export: a cancellation, a reassignment, a time change, a new case, a row pasted twice, a look-alike under a new ID |
| `data/change-requests.csv` | 8 requests from surgeons and the anesthesiologist, valid and invalid |
| `data/roster.csv` | Who is a surgeon, the anesthesiologist, or an admin |
| `flow/flow-design.md` | Lists, permissions and the three flows step by step |
| `docs/why-not-ten-excel-files.md` | One page for the client on why the split-workbook design breaks |
| `scripts/scrub.py` | Teaching model of the same rules → `out/sync-log.md`, `out/requests-result.csv`, `out/master-after.csv` |
| `scripts/make_data.py` | Regenerates the data |
| `tests/test_scrub.py` | 6 tests (no duplicates, re-import keeps surgeon values, own case + two fields only, anesthesia confirm, cancelled kept and locked, reassignment re-shares) |
| `architecture.*` | Diagram (PNG / SVG / editable DOT); `scripts/diagram.py` redraws it |

## How to use
1. `python scripts/scrub.py` → import 2 cancels 1, re-shares 1, updates 1, creates 1, skips the pasted row, flags the
   look-alike; 4 requests applied and 4 rejected with a reason.
2. `python -m pytest tests` → 6 passed.
3. In a trial tenant: create the private site and the two lists from `flow/flow-design.md`, add three test users
   (two surgeons, one anesthesiologist), build Flow 1 and Flow 2, and sign in as each user to check what they see.

Checked on Microsoft Learn on 25 Dec 2026: SharePoint connector actions *Grant access to an item or a folder* and
*Stop sharing an item or a file* (the connection must be a list owner; no external users); unique permissions per list
supported up to 50,000, recommended 5,000; list item-level permissions (read/edit own items) for the request list.
