"""Draw the Day 68 TUNNEL architecture with the shared series styling (tools/diagrams.py)."""
import pathlib, sys

REPO = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "tools"))
from diagrams import b, cluster, n, render  # noqa: E402

body = (
    n("mob", b("iPhone · iPad · Android", "Defender app = Tunnel client"), "user")
    + n("desk", b("Mac · Windows PC", "built-in IKEv2 client"), "user")
    + cluster("intune", "Microsoft Intune (Plan 1)", "m365",
        n("comp", b("Compliance policies", "OS minimum · passcode · encryption"), "m365")
        + n("vpnp", b("VPN profiles", "Tunnel site · IKEv2 + certificate"), "m365")
        + n("sso", b("Enterprise SSO plug-in", "Apple device identity for CA"), "m365"))
    + cluster("entra", "Microsoft Entra ID (P1)", "azure",
        n("ca", b("CA101 require compliant device", "report-only → On, wave by wave"), "azure")
        + n("bg", b("2 break-glass accounts", "excluded from every policy"), "azure"))
    + n("m365", b("Outlook · OneDrive · Teams · SharePoint"), "m365")
    + cluster("host", "Hosting provider · private network 10.20.0.0/24", "doc",
        n("tun", b("Microsoft Tunnel Gateway", "Ubuntu 24.04 · Docker · TCP/UDP 443"), "doc")
        + n("ike", b("strongSwan IKEv2", "small Linux VM"), "doc")
        + n("srv", b("fs01 · erp01 · print01", "db01: app only, never via VPN"), "doc"))
    + n("kit", b("tunnel.py", "audit · readiness · lockout · plan"), "doc")
    + """  comp -> ca [label="compliance state"];
  mob -> ca [label="sign in"]; desk -> ca [label="sign in"]; ca -> m365 [label="grant if compliant"];
  vpnp -> mob [style=dashed, label="profiles"]; vpnp -> desk [style=dashed];
  mob -> tun [label="per-app / always-on"]; desk -> ike [label="IKEv2"];
  tun -> srv [label="allowed ports"]; ike -> srv;
  bg -> ca [style=dotted, label="never applied"];
  sso -> mob [style=dotted, label="Apple only"]; sso -> desk [style=dotted];
  kit -> ca [style=dotted, label="who would be locked out?"];
"""
)

render("day-68-tunnel-intune-compliance-vpn",
       "Day 68 · TUNNEL — Tidy profiles, Uniform compliance, Network to the servers, No lock-outs, Enrol everyone, Leave a runbook",
       "Compliant devices only for Microsoft 365, plus a VPN from every managed device to hosted servers", body)
