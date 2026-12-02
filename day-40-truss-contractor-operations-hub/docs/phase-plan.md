# Five phases, each with a working release and an acceptance gate

| Phase | Scope | Acceptance gate (client signs) |
|---|---|---|
| 1. Foundation | Environments (dev/test/prod), solution, Job + External Reference + hierarchy tables, security model, ALM pipeline | Security matrix demo with 6 test users; job registry loaded from a CSV export |
| 2. Integrations | CRM, PM (webhooks) and ACCT (custom connector) into staging + upsert flows, error queue | 50 replayed events, 0 duplicates, every failure visible in the error queue |
| 3. Hub app | Model-driven app, six role workspaces, Field custom page, PO / work order / AP inbox modules | Each role completes its top 3 tasks without help |
| 4. Client portal | Power Pages, four access levels, proposals, approvals and sign-off | Four test contacts see exactly what `security_check.py` predicts |
| 5. Reporting | Six Power BI reports with RLS embedded in the hub, commission tracker hardening | RLS test matrix passes; executives sign off WIP and cash forecast |

Price each phase separately and state assumptions (API access to each SaaS, sandbox accounts, number
of users per role, data migration volume).
