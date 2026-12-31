# LATCH stage plan (fixed price, paid per stage)

Every change goes to the **test copy** first, then waits for written approval before Production.

| Stage | Hours | What | Done when |
|---|---|---|---|
| 1 · Check the setup | ~5 | Read handover notes, inventory Azure resources, Key Vault, app settings, GitHub Actions; test the draft release fix on test | A green deploy to the test slot; findings list signed off |
| 2 · Fix launch problems | ~5 | Fix whatever stops sign-in or finishing a programme (client's test list) | Client's test list passes on test, then live after approval |
| 3 · Microsoft & security updates | 5–10 | Key Vault to Azure RBAC; email from SMTP AUTH to Graph `sendMail`; rotate passwords and keys; deploy with OIDC | `out/findings.md` is empty on a re-run against the new settings export |
| Hypercare | as agreed | Reachable until the launch settles | Separate, pre-priced |

Out of scope unless priced separately: the .NET 5 → supported LTS upgrade (.NET 5 has been out of support for years; plan it as the next piece of work).
