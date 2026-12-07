"""Draw the Day 46 MIRROR architecture with the shared series styling (tools/diagrams.py)."""
import pathlib, sys

REPO = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "tools"))
from diagrams import b, cluster, n, render  # noqa: E402

body = (
    n("emp", b("Employees", "Arabic or English profile"), "user")
    + n("mgr", b("Manager", "has Oracle approvals"), "user")
    + cluster("m365", "Microsoft 365 (SharePoint Online)", "m365",
        n("home", b("Home site", "communication site · RTL<br/>news · links · media · people"), "m365")
        + n("dept", b("5 department sites", "one site template · hub"), "m365")
        + n("wp", b("SPFx web part", "My Oracle tasks · AadHttpClient"), "m365")
        + n("tr", b("Multilingual pages", "Arabic default · English translation"), "m365"))
    + cluster("az", "Azure", "azure",
        n("entra", b("Entra ID", "SSO · API access approval"), "azure")
        + n("fn", b("Azure Function /api/my-tasks", "Easy Auth · read-only · 20 tasks"), "azure")
        + n("map", b("user_map.csv", "Entra UPN → Oracle user"), "doc"))
    + n("ora", b("Oracle Fusion Cloud (external)", "BPM task list · client configures"), "user")
    + """  emp -> home [label="browse"]; home -> dept [label="hub nav"]; home -> tr [style=dashed];
  mgr -> wp [label="opens home page"]; wp -> entra [label="token for API", dir=both];
  wp -> fn [label="GET my-tasks + token"]; fn -> map [style=dotted];
  fn -> ora [label="as this manager:\\npending tasks", dir=both];
  fn -> wp [label="trimmed JSON", style=dashed]; wp -> ora [label="open to approve", style=dotted];
"""
)

render("day-46-mirror-bilingual-intranet-oracle-tasks",
       "Day 46 · MIRROR — Multilingual Intranet, Right-to-left, Read-only approvals, One sign-in, Roll-out",
       "Bilingual SharePoint intranet with a per-manager Oracle approvals web part", body)
