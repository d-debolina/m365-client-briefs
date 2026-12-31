# Handover notes (fictional, from the previous developers)

- App: Contoso Programs portal. React + TypeScript front end, ASP.NET Core API on .NET 5, Azure SQL, one App Service, one Function app for reminder emails.
- Deploys: GitHub Actions workflow `deploy.yml`, uses a client secret for `github-deploy-sp`. Last green run: months ago.
- Emails (welcome, reminders, certificates) go out over SMTP from `programs@contoso.example` with a username and password.
- Key Vault `kv-contoso-programs` uses access policies. A former developer still has full access.
- Draft fix for the failing release is in branch `fix/release-node-version` (untested).
- Launch date for the next client cohort: fixed. Nothing may change in Production without written approval.
