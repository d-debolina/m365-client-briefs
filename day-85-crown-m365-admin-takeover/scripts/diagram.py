"""Draw the Day 85 CROWN architecture with the shared series helpers."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from diagrams import n, b, cluster, render

body = (
    n("owner", b("Business owner", "daily account stays a normal user"), "user")
    + n("safe", b("Two passkeys per break-glass account", "separate safes · named custodians"), "user")
    + cluster("entra", "Microsoft Entra ID", "azure",
        n("bg", b("breakglass1 · breakglass2", "Global Administrator · no licence"), "azure")
        + n("adm", b("pat.admin", "Global + Billing Administrator · MFA"), "azure")
        + n("ua", b("User Administrator", "day-to-day changes"), "azure")
        + n("leaver", b("Leaver account", "blocked · sessions revoked · roles removed last"), "azure"))
    + cluster("m365", "Microsoft 365", "m365",
        n("mac", b("Microsoft 365 admin center", "users · licences · billing"), "m365")
        + n("mbx", b("Shared mailbox", "leaver's mail, owner has access"), "m365")
        + n("alert", b("Sign-in alert", "any break-glass sign-in"), "m365"))
    + n("repo", b("Repo: CROWN rules model", "findings · target roles · lock-out-safe order"), "doc")
    + """  owner -> adm [label="separate admin sign-in"]; adm -> mac; safe -> bg [label="emergency only", style=dashed];
  bg -> alert [style=dashed]; adm -> leaver [label="remove roles after new admins work"]; leaver -> mbx [label="convert"];
  adm -> ua [label="delegates"]; repo -> adm [style=dotted];
""")
render("day-85-crown-m365-admin-takeover", "Day 85 · CROWN — Claim the tenant, Recovery accounts, Own the billing, Wind down the leaver, Name the roles",
       "Replacing a departed Microsoft 365 administrator without locking anyone out", body)
