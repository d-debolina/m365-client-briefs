# Dataverse tables (solution: BRIEF, prefix `brf_`)

| Table | Key columns | Notes |
|---|---|---|
| `brf_person` (Responsibility map) | Name, Role, Department, Email, Topics (text, `;`-separated), Escalate to (lookup → person) | Loaded from `data/people.csv` |
| `brf_commitment` | ID (autonumber `C-{SEQNUM:4}`), Summary, Owner (lookup → person), Due (date only), Status (Choice: Proposed / Open / Done / Cancelled), Needs date (Yes/No), Source type (Choice: Email / Meeting / Chat), Source ID, Evidence (multiline), monday item ID, Approved by, Approved on | Auditing **on** |
| `brf_decision` | Summary, Evidence, Source type, Source ID, Decided on, Recorded by | Auditing **on** |
| `brf_source` | Source ID, Type, Received, From, Subject, Link (URL to the mail or the meeting recap) | One row per processed email/transcript, so nothing is processed twice |

Security roles
- **BRIEF Office** (Chief of Staff, assistants): read/write all rows.
- **BRIEF Executive** (Chairman): read all, update Status.
- **BRIEF Owner** (department heads): read/update rows where they are the owner (row ownership or a team per department).

Turn on Dataverse auditing for the environment and for `brf_commitment` and `brf_decision`.
