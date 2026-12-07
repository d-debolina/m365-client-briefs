# How MIRROR gets *each manager's own* Oracle tasks

The Oracle Fusion "Retrieve a Task List" endpoint (`GET /bpm/api/4.0/tasks`) returns the task list of the
**user who calls it**. So the real question is: *as whom does the middleware call Oracle?*

| Option | How | Verdict |
|---|---|---|
| A. Per-user token (recommended) | Oracle's identity domain trusts Microsoft Entra (federated SSO). The middleware exchanges the manager's identity for an Oracle token for that same user and calls the task list as them. | Best: Oracle enforces its own rules, no shared super-user. Needs the client's Oracle admin to set up the trust and token exchange. |
| B. Integration user with a filter | One Oracle integration account with permission to query other users' tasks; the middleware filters by assignee. | Works, but that account can see everyone's approvals. Only with a read-only role, strict filtering in code (like `my_pending_tasks`), logging, and the client's written sign-off. |
| C. Copy tasks on a schedule | A job copies tasks into SharePoint/Dataverse every few minutes. | Avoid: stale data and a second copy of sensitive approvals. |

Whatever you choose, the user identity comes **only** from the validated Entra token (Easy Auth header),
never from a query string. Map Entra UPN → Oracle username in a table HR owns (`data/user_map.csv` in the demo).

Oracle-side details (OAuth client, scopes, identity-domain federation) are the client's to configure and
change between Oracle releases – confirm them with their Oracle admin and the Oracle docs, not with this file.
