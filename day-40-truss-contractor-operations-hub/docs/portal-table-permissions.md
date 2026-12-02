# Power Pages: four levels of "see only your own"

Contact → Account is built in. TRUSS adds a custom **Portal Access** table (Contact, Level, Portfolio,
Region, Property, Unit lookups) so one person can hold several scopes.

| Web role | Parent permission | Child permissions (Parent access type) |
|---|---|---|
| Portfolio viewer | Portal Access – **Contact** access | → Portfolio → Region → Property → Unit, Proposal, Material, Approval |
| Region viewer | Portal Access – **Contact** access | → Region → Property → Unit, Proposal, Material, Approval |
| Property viewer | Portal Access – **Contact** access | → Property → Unit, Proposal, Material, Approval |
| Unit viewer | Portal Access – **Contact** access | → Unit → Proposal (unit), Approval |

Rules:
- No **Global** access on any business table. Anonymous role: no table permissions at all.
- Approvals/sign-off: Write only on the Approval table, only the decision and comment columns
  (Web API column allow-list if you expose it).
- Test with the four sample contacts in `data/portal_contacts.csv`; `scripts/security_check.py`
  prints what each one should see so you can compare with the live site.
