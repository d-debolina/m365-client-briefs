"""Generate the fictional LATCH sample data (Contoso-style). Run from the day folder: python scripts/make_data.py"""
import csv, json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[1]
D = ROOT / "data"; D.mkdir(exist_ok=True)

# Current Key Vault access policies (legacy model) on the fictional vault kv-contoso-programs
policies = [
    {"principal": "app-contoso-programs (system-assigned MI)", "type": "ManagedIdentity", "secrets": ["get", "list"], "keys": [], "certificates": [], "still_needed": True},
    {"principal": "github-deploy-sp", "type": "ServicePrincipal", "secrets": ["get", "list", "set"], "keys": [], "certificates": [], "still_needed": True},
    {"principal": "alex.former-dev@contoso.example", "type": "User", "secrets": ["all"], "keys": ["all"], "certificates": ["all"], "still_needed": False},
    {"principal": "sam.owner@contoso.example", "type": "User", "secrets": ["get", "list", "set", "delete"], "keys": [], "certificates": [], "still_needed": True},
    {"principal": "func-contoso-reminders (system-assigned MI)", "type": "ManagedIdentity", "secrets": ["get"], "keys": [], "certificates": [], "still_needed": True},
]
(D / "keyvault-access-policies.json").write_text(json.dumps({"vault": "kv-contoso-programs", "enableRbacAuthorization": None, "accessPolicies": policies}, indent=2))

# App settings as exported from the App Service (values are fake placeholders)
settings = {
    "ConnectionStrings__Db": "Server=tcp:sql-contoso-programs.database.example,1433;User ID=appuser;Password=FAKE-NotARealPassword1",
    "Smtp__Host": "smtp.office365.com",
    "Smtp__Port": "587",
    "Smtp__User": "programs@contoso.example",
    "Smtp__Password": "FAKE-mailbox-password",
    "Jwt__SigningKey": "@Microsoft.KeyVault(VaultName=kv-contoso-programs;SecretName=JwtSigningKey;SecretVersion=3f9a1c)",
    "Storage__ConnectionString": "@Microsoft.KeyVault(VaultName=kv-contoso-programs;SecretName=StorageConn)",
    "Reports__ApiKey": "@Microsoft.KeyVault(VaultName=kv-contoso-programs;SecretName=ReportsApiKey)",
    "ASPNETCORE_ENVIRONMENT": "Production",
}
(D / "app-settings.json").write_text(json.dumps(settings, indent=2))

secrets = [
    ("JwtSigningKey", "signing key", "app", "2024-03-02", "Key Vault (pinned version)"),
    ("StorageConn", "storage connection string", "app", "2023-11-20", "Key Vault"),
    ("ReportsApiKey", "third-party API key", "app", "2025-06-14", "Key Vault"),
    ("DbPassword", "SQL login password", "app", "2022-09-01", "inline app setting"),
    ("SmtpPassword", "mailbox password", "app", "2022-09-01", "inline app setting"),
    ("GitHubDeploySecret", "client secret for github-deploy-sp", "pipeline", "2024-01-10", "GitHub repo secret"),
]
with open(D / "secrets-inventory.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["name", "kind", "used_by", "last_rotated", "stored_in"]); w.writerows(secrets)

(D / "handover-notes.md").write_text("""# Handover notes (fictional, from the previous developers)

- App: Contoso Programs portal. React + TypeScript front end, ASP.NET Core API on .NET 5, Azure SQL, one App Service, one Function app for reminder emails.
- Deploys: GitHub Actions workflow `deploy.yml`, uses a client secret for `github-deploy-sp`. Last green run: months ago.
- Emails (welcome, reminders, certificates) go out over SMTP from `programs@contoso.example` with a username and password.
- Key Vault `kv-contoso-programs` uses access policies. A former developer still has full access.
- Draft fix for the failing release is in branch `fix/release-node-version` (untested).
- Launch date for the next client cohort: fixed. Nothing may change in Production without written approval.
""")
print("data written")
