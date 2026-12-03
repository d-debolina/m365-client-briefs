# SharePoint structure

Site: **Pre-Production** (private to appraisal staff)

| Item | Type | Key columns |
|---|---|---|
| Assignments | List | AssignmentID, Property, Address, County, ParcelID, PropertyType, Due, Status (New / Collecting / Needs review / Ready / Delivered) |
| Evidence | Document library | AssignmentID, SourceID, DocType, RetrievedAt, SourceURL, SHA256 — one folder per assignment |
| Field values | List | AssignmentID, Field, Value, Status (Accepted / Exception / Resolved), SourceID, EvidenceLinks, ResolvedBy, Note |
| Source registry | List | SourceID, Name, Method (api / download / computer_use / licensed_export), Priority |

Naming: `Evidence/<AssignmentID>/<AssignmentID>_<SourceID>_<DocType>_<YYYY-MM-DD>.pdf` (see `scripts/evidence_name.py`).
Turn on versioning in Evidence and make the library read-only for everyone except the flow's service account and the
pre-pro lead, so source files can't be edited after capture. Apply a retention label that matches the firm's workfile policy.
