import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from diagrams import n, b, cluster, render
body = (
  n("eng", b("Deployment engineer", "time-limited SharePoint Admin"), "user")
  + n("gate", b("pilot.py gates", "test first · WhatIf · go-ahead<br/>reconcile · grants · clearances"), "doc")
  + cluster("t", "Test tenant (first)", "m365",
      n("tscripts", b("PnP scripts 00–14", "-WhatIf → Live → -Verify"), "m365"))
  + cluster("m365", "Production tenant · 2 pilot sites", "m365",
      n("hub", b("Hub + entity sites", "libraries · columns · lists"), "m365")
      + n("cat", b("App catalog", "SPFx .sppkg"), "m365")
      + n("api", b("API access page", "Global Admin approves Graph"), "m365")
      + n("pv", b("Purview labels", "executed record · event-based"), "m365"))
  + cluster("az", "Azure", "azure",
      n("fd", b("Decision service", "Function · Node 22"), "azure")
      + n("fr", b("Record-folder service", "Function · PowerShell"), "azure")
      + n("kv", b("Key Vault", "Key Vault references"), "azure")
      + n("ent", b("Entra ID", "managed identity · Sites.Selected"), "azure"))
  + n("src", b("File shares", "Inventory → Preview → Copy<br/>Reconcile → Cutover"), "doc")
  + """  eng -> tscripts [label="1 · rehearse"]; tscripts -> hub [label="2 · same scripts"];
  eng -> cat [label="upload"]; cat -> api [label="permission request"];
  hub -> fr [label="list change", style=dashed]; fr -> ent; fd -> ent; fr -> kv; fd -> kv;
  ent -> hub [label="2 sites only"]; hub -> pv [style=dotted];
  src -> hub [label="migrate"]; gate -> eng [label="go / no-go", style=dotted];
""")
render("day-77-pilot-spfx-intranet-deploy", "Day 77 · PILOT — Preview, Install, Least-privilege, Observe, Test",
       "Deploying a finished SharePoint intranet package: test tenant first, two pilot sites, nothing by hand", body)
