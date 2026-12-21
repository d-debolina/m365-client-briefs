# SPANNER run report

- Service lines: 2 created, 1 updated, 2 unchanged, 1 rejected (4 rows in Dataverse)
- Submissions: 4 to post, 1 duplicate skipped, 2 held
- Reconciliation: 3 differences
- Test vs Live: 6 differences

## Orders

- SO-1001: Ready to complete
- SO-1002: 1 of 2 submitted
- SO-1003: 0 of 1 submitted

## Issues

- **High** · Sync · line without a full key: Tailspin Hotel
- **Medium** · Allocation · Alex: A-01 overlaps A-03
- **Medium** · Submission · s-0005: customer signature missing
- **Medium** · Submission · s-0006: allocation not found
- **High** · Reconcile · s-0001: posted 2 times
- **High** · Reconcile · s-0003: missing in Business Central
- **High** · Reconcile · s-0004: hours or stock differ
- **High** · Environment · variable spn_BCEnvironment in Live still points to Test (Sandbox)
- **High** · Environment · variable spn_SiteUrl in Live still points to Test (https://contoso.example/sites/EngineerTest)
- **High** · Environment · variable spn_LibraryName has no value in Live
- **Medium** · Environment · connection Business Central in Live belongs to a person (alex.maker)
- **Medium** · Environment · connection SharePoint in Live belongs to a person (alex.maker)
- **High** · Environment · flow 'Post submission' is Off in Live
