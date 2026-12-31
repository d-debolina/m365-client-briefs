"""Draw the Day 84 LATCH architecture with the shared series helpers."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from diagrams import n, b, cluster, render

body = (
    n("users", b("Programme participants", "sign in · finish modules"), "user") + n("owner", b("Business owner", "approves each stage"), "user")
    + cluster("gh", "GitHub", "doc",
        n("gha", b("GitHub Actions", "OIDC federated credential<br/>no stored client secret"), "doc"))
    + cluster("az", "Azure", "azure",
        n("app", b("App Service", "React + ASP.NET Core API<br/>system-assigned managed identity"), "azure")
        + n("slot", b("Test copy", "every change lands here first"), "azure")
        + n("kv", b("Key Vault", "Azure RBAC · Secrets User / Officer<br/>versionless references"), "azure")
        + n("sql", b("Azure SQL", "Entra auth for the app identity"), "azure"))
    + cluster("m365", "Microsoft 365", "m365",
        n("msgraph", b("Microsoft Graph sendMail", "app-only token"), "m365")
        + n("exo", b("Exchange Online", "RBAC for Applications<br/>scope: one sender mailbox"), "m365"))
    + n("repo", b("Repo: LATCH rules model", "RBAC plan · secret scan · rotation order"), "doc")
    + """  users -> app; gha -> slot [label="deploy"]; slot -> app [label="swap after approval"]; owner -> slot [label="tests & signs off", style=dashed];
  app -> kv [label="Key Vault references"]; app -> sql [label="token"]; app -> msgraph [label="send as programs@"];
  msgraph -> exo [label="scoped Mail.Send"]; repo -> kv [style=dotted]; repo -> app [label="settings export", style=dotted];
""")
render("day-84-latch-azure-app-security-handover", "Day 84 · LATCH — Least-privilege vault, Authenticated mail, Turned-over secrets, Checked releases, Handover",
       "Taking over a small Azure web app: Key Vault to RBAC, SMTP passwords to Graph, every secret rotated, test copy first", body)
