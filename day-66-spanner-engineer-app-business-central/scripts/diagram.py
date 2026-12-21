"""Redraw the Day 66 SPANNER architecture with the shared series styling."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from diagrams import n, b, cluster, render

body = (
    n("eng", b("Engineer", "phone, often no signal"), "user")
    + n("disp", b("Dispatcher", "plans the week"), "user")
    + cluster("bc", "Business Central (system of record)", "azure",
        n("so", b("Service orders · items", "custom API page if needed"), "azure")
        + n("jnl", b("Hours and stock postings", "submission ID stored"), "azure"))
    + cluster("pp", "Power Platform (Dev → Test → Live)", "pp",
        n("sync", b("Flow 1 · Sync service lines", "find by business key, then add or update"), "pp")
        + n("dv", b("Dataverse", "Service Line · Allocation · Submission<br/>alternate keys"), "pp")
        + n("app", b("Engineer canvas app", "offline-first, offline profile"), "pp")
        + n("post", b("Flow 2 · Post submission", "once per submission ID"), "pp")
        + n("rec", b("Flow 4 · Nightly reconciliation", "app vs Business Central"), "pp"))
    + cluster("m365", "Microsoft 365", "m365",
        n("sp", b("SharePoint", "job sheets · photos (Flow 3)"), "m365")
        + n("teams", b("Teams", "exceptions for the office"), "m365"))
    + n("twin", b("spanner.py offline twin", "same rules · sample data · tests"), "doc")
    + """  so -> sync [label="changes"]; sync -> dv [label="upsert"];
  disp -> dv [label="allocations"]; dv -> app [label="offline sync", dir=both];
  eng -> app [label="hours, parts, photos, signature"];
  dv -> post [label="Submitted"]; post -> jnl; dv -> sp [label="Flow 3"];
  jnl -> rec [style=dashed, constraint=false]; dv -> rec; rec -> teams [label="differences"];
  post -> teams [style=dashed, label="held"];
  twin -> post [style=dotted];
""")
render("day-66-spanner-engineer-app-business-central",
       "Day 66 · SPANNER — Sync, Permissions, Allocations, No-signal, No-duplicates, Environments, Reconciliation",
       "Rescuing an engineer app on Power Apps, Dataverse, Business Central and SharePoint", body)
