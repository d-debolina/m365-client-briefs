"""Draw the Day 81 PHASE architecture with the shared series styling (tools/diagrams.py)."""
import pathlib, sys

REPO = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "tools"))
from diagrams import b, cluster, n, render  # noqa: E402

body = (
    n("lead", b("Delivery lead", "plan.csv · gates.md"), "user")
    + n("chk", b("phase.py", "dependencies · 6/12-week fit · CA · DLP"), "doc")
    + cluster("id", "P · Protect identities (Entra ID P2)", "azure",
        n("ca", b("Conditional Access", "report-only → On · break-glass excluded"), "azure")
        + n("pim", b("PIM", "eligible admins · approval"), "azure"))
    + cluster("dev", "H · Harden devices (Intune)", "m365",
        n("int", b("Intune", "Autopilot · Apple ADE · compliance"), "m365")
        + n("dev", b("~750 devices", "Windows + macOS, in waves"), "user"))
    + cluster("xdr", "A · Arm the defenders (Defender XDR)", "cs",
        n("mde", b("Defender for Endpoint", "onboarded through Intune"), "cs")
        + n("mdo", b("Defender for Office 365", "preset policies"), "cs")
        + n("inc", b("Incident queue", "one view across workloads"), "cs"))
    + cluster("pv", "S · Seal the data (Purview)", "pp",
        n("lab", b("Sensitivity labels", "default + container labels"), "pp")
        + n("dlp", b("DLP", "simulation → tips → block"), "pp")
        + n("irm", b("Insider Risk + eDiscovery", "pseudonymised · new experience"), "pp"))
    + cluster("col", "Collaboration + backup", "m365",
        n("spo", b("SharePoint · OneDrive · Teams", "sharing defaults · guest expiry"), "m365")
        + n("bk", b("Microsoft 365 Backup", "pay-as-you-go · timed restore tests"), "m365"))
    + n("out", b("E · Evidence & handover", "gate evidence · as-built · training"), "doc")
    + """  lead -> chk; chk -> ca [label="week 2–4"]; ca -> pim [style=dotted];
  chk -> int [label="week 2–7"]; int -> dev; int -> mde [label="EDR policy"];
  dev -> ca [label="compliant device", style=dashed];
  mde -> inc; mdo -> inc;
  chk -> lab [label="week 5–10"]; lab -> dlp; dlp -> irm [label="Adaptive Protection"];
  chk -> spo [label="week 5"]; spo -> bk;
  inc -> out; irm -> out; bk -> out [label="restore log"]; pim -> out;
"""
)

render("day-81-phase-a5-security-rollout",
       "Day 81 · PHASE — Protect identities, Harden devices, Arm the defenders, Seal the data, Evidence &amp; handover",
       "A gated Microsoft 365 A5/E5 security and compliance rollout: 6-week essential track, 12-week full plan", body)
