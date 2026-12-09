"""Draw the Day 50 SETTLE architecture with the shared series styling (tools/diagrams.py)."""
import pathlib, sys

REPO = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "tools"))
from diagrams import b, cluster, n, render  # noqa: E402

body = (
    n("staff", b("3 staff", "partner · accountant · office manager"), "user")
    + n("caller", b("Clients calling", "office number"), "user")
    + n("dns", b("DNS host", "MX · SPF · DKIM · DMARC"), "doc")
    + n("carrier", b("Current carrier", "number port"), "doc")
    + cluster("m365", "Microsoft 365 tenant (Business Premium)", "m365",
        n("exo", b("Exchange Online", "new primary domain · old aliases"), "m365")
        + n("entra", b("Entra ID", "MFA · Conditional Access · 2 emergency accounts"), "m365")
        + n("intune", b("Intune", "auto-enrollment · compliance · BitLocker"), "m365")
        + n("spo", b("SharePoint site 'Clients'", "folders · sharing: existing guests"), "m365")
        + n("tp", b("Teams Phone", "Calling Plan · auto attendant · shared voicemail"), "m365"))
    + n("lap", b("3 Windows laptops", "Entra join from Settings, no reset"), "user")
    + cluster("kit", "SETTLE kit (repo)", "doc",
        n("py", b("settle.py", "preflight · dns · checklist · handover"), "doc")
        + n("ps", b("check-mail.ps1", "aliases · DKIM"), "doc"))
    + """  staff -> entra [label="sign in + MFA"]; staff -> exo; staff -> spo;
  lap -> entra [label="join"]; entra -> intune [label="enroll"];
  dns -> exo [label="mail flow + auth", style=dashed];
  carrier -> tp [label="port", style=dashed]; caller -> tp; tp -> exo [label="voicemail", style=dotted];
  py -> dns [label="records", style=dotted]; ps -> exo [label="verify", style=dotted];
  py -> staff [label="handover", style=dotted];
"""
)

render("day-50-settle-small-firm-m365-setup",
       "Day 50 · SETTLE — Switch, Email auth, Tighten sign-in, Take in laptops, Library, Extension",
       "A 3-person firm's Microsoft 365 done properly: new domain, secure sign-in, managed laptops, one site, one phone line", body)
