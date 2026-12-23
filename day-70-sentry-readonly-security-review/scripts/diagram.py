"""Draw the Day 70 SENTRY architecture with the shared series styling (tools/diagrams.py)."""
import pathlib, sys

REPO = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "tools"))
from diagrams import b, cluster, n, render  # noqa: E402

body = (
    n("rev", b("Reviewer", "named guest · MFA · read-only"), "user")
    + n("q", b("Collect", "queries/*.kql · collect-readonly.ps1"), "doc")
    + cluster("az", "Azure (authorised subscriptions)", "azure",
        n("mdc", b("Defender for Cloud", "recommendations CSV · Foundational CSPM"), "azure")
        + n("arg", b("Azure Resource Graph", "RBAC · NSGs · storage · Key Vault · locks"), "azure")
        + n("bk", b("Recovery Services vaults", "Backup Reader"), "azure"))
    + cluster("m365", "Microsoft 365 tenant (Global Reader)", "m365",
        n("entra", b("Entra ID", "roles · CA · sign-in activity · consents"), "m365")
        + n("exo", b("Exchange Online", "auto-forwarding · mailbox forwarding"), "m365")
        + n("spo", b("SharePoint / OneDrive", "sharing settings"), "m365"))
    + n("exp", b("data/ exports", "CSV + JSON, approved storage"), "doc")
    + n("adm", b("Client admin", "inbox rules · Secure Score"), "user")
    + n("py", b("sentry.py", "normalise · rate · rank"), "doc")
    + n("log", b("Evidence log (CSV)", "verified · client-supplied · sampled"), "doc")
    + n("brief", b("Technical brief", "+ blind spots"), "doc")
    + n("lead", b("Advisory lead", "writes the client report"), "user")
    + """  rev -> q;
  q -> mdc; q -> arg; q -> bk; q -> entra; q -> exo; q -> spo;
  mdc -> exp; arg -> exp; bk -> exp; entra -> exp; exo -> exp; spo -> exp;
  adm -> exp [style=dashed, label="client-supplied"];
  exp -> py; py -> log; py -> brief; log -> lead; brief -> lead;
"""
)

render("day-70-sentry-readonly-security-review",
       "Day 70 · SENTRY — Scope, Export, Normalise, Triage, Rank, Yield",
       "A read-only Azure + Microsoft 365 security review: nothing installed, nothing changed", body)
