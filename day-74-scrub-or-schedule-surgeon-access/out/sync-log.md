# SCRUB sync log (fictional data)

Import 1 created 27 cases and shared each one with its surgeon only.

| Run | Case | Action | Detail |
|---|---|---|---|
| import 2 | OR-0004 | cancel | status Cancelled, item kept |
| import 2 | OR-0006 | reassign | stop sharing, grant Read to j.mensah@fabrikamhealth.example (was f.haddad@fabrikamhealth.example) |
| import 2 | OR-0008 | update | StartTime |
| import 2 | OR-0028 | create | grant Read to c.lindqvist@fabrikamhealth.example + Anesthesia group |
| import 2 | OR-0011 | skip | same CaseID twice in this import |
| import 2 | OR-0029 | flag | looks like OR-0013 (same slot and patient), not created |
