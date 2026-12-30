"""Draw the Day 83 PORCH architecture with the shared series helpers."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from diagrams import n, b, cluster, render

body = (
    n("emp", b("Employee"), "user") + n("mgr", b("Manager"), "user") + n("coord", b("Office coordinator"), "user")
    + cluster("m365", "Microsoft 365 – PORCH communication site", "m365",
        n("home", b("Home page", "Hero · News · Events · Quick links · People"), "m365")
        + n("cal", b("Company Calendar list", "holidays · away · remote · court / council"), "m365")
        + n("tor", b("Time Off requests list", "users see only their own items"), "m365")
        + n("sop", b("SOP library", "content type · content approval · review dates"), "m365")
        + n("docs", b("Team document libraries", "Property Mgmt · Restorations · Operations"), "m365")
        + n("hr", b("HR &amp; Payroll library", "unique permissions"), "m365"))
    + cluster("pp", "Power Automate (standard connectors)", "pp",
        n("flow", b("PORCH-1 Time off → calendar", "manager approval · no private reason"), "pp"))
    + cluster("az", "Entra ID", "azure",
        n("entra", b("Profiles + Manager", "People web part · org chart · directory"), "azure"))
    + n("repo", b("Repo: rules model", "calendar privacy · SOP reviews · permission check"), "doc")
    + """  emp -> home [label="reads"]; emp -> tor [label="request"]; tor -> flow; flow -> mgr [label="approval"];
  flow -> cal [label="'Name – Away'"]; coord -> cal [label="holidays, hearings"]; cal -> home [label="Events web part"];
  entra -> home [label="People web part"]; flow -> entra [label="Get manager", style=dashed];
  coord -> sop [label="publish"]; sop -> home [style=dashed]; repo -> cal [style=dotted];
""")
render("day-83-porch-small-company-intranet", "Day 83 · PORCH — People, Org chart, Rota calendar, Company news, How-we-work SOPs",
       "A branded SharePoint communication site for a company under 20 people, with a privacy-safe time-off calendar", body)
