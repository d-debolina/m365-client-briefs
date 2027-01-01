"""Draw the Day 86 CHORUS architecture with the shared series helpers."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from diagrams import n, b, cluster, render

body = (
    n("user", b("Case owner", "asks in Teams"), "user")
    + n("appr", b("Approver(s)", "case owner · finance lead"), "user")
    + cluster("cs", "Copilot Studio (standard harness)", "cs",
        n("orch", b("CHORUS orchestrator", "only agent that replies"), "cs")
        + n("reader", b("Reader", "child agent · SharePoint knowledge"), "cs")
        + n("checker", b("Checker", "child agent"), "cs")
        + n("drafter", b("Drafter", "child agent"), "cs"))
    + cluster("pp", "Agent flows", "pp",
        n("fcheck", b("Check pack", "HTTP with Microsoft Entra ID"), "pp")
        + n("fdraft", b("Draft memo", "Populate a Word template"), "pp")
        + n("fappr", b("Request approval", "Teams approval / multistage (preview)"), "pp")
        + n("audit", b("Dataverse chr_auditevent", "create-only audit rows"), "pp"))
    + cluster("m365", "Microsoft 365", "m365",
        n("teams", b("Microsoft Teams", "channel for CHORUS"), "m365")
        + n("sp", b("SharePoint", "Supplier Packs · Review memos"), "m365")
        + n("purview", b("Purview Audit", "CopilotInteraction records"), "m365"))
    + cluster("az", "Azure", "azure",
        n("fn", b("Azure Function /api/check", "Python · rules.json · Entra auth"), "azure"))
    + """  user -> teams -> orch;
  orch -> reader [label="1 read"]; reader -> sp [label="cited values"];
  orch -> checker [label="2 check"]; checker -> fcheck; fcheck -> fn [label="JSON"];
  orch -> drafter [label="3 draft"]; drafter -> fdraft; fdraft -> sp [label="memo DRAFT"];
  orch -> fappr [label="4 approve"]; fappr -> appr [label="Teams"];
  fcheck -> audit [style=dashed]; fdraft -> audit [style=dashed]; fappr -> audit [style=dashed];
  orch -> purview [style=dotted, label="automatic"];
""")
render("day-86-chorus-multi-agent-document-review",
       "Day 86 · CHORUS — Coordinator, Human approval, Orchestrated specialists, Reconciled documents, Unified audit, Sourced answers",
       "An orchestrator agent with three child agents: read, check, draft, then a person approves", body)
