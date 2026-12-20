"""Draw the Day 65 STAGE architecture with the shared series styling."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from diagrams import n, b, cluster, render

body = (
    n("emp", b("Employee", "Teams or Microsoft 365 Copilot"), "user")
    + cluster("cs", "Copilot Studio", "cs",
        n("agent", b("STAGE agent", "scope → research → outline → build"), "cs")
        + n("ok", b("User approves outline", "nothing is built before a yes"), "cs"))
    + cluster("know", "Knowledge (signed-in user's permissions)", "m365",
        n("sp", b("SharePoint sites", "reports · case studies · brand"), "m365")
        + n("cf", b("Confluence Cloud", "Copilot connector, ACLs kept"), "m365")
        + n("web", b("Web search (optional)", "Bing · marked External"), "cs"))
    + cluster("pp", "Power Platform", "pp",
        n("flow", b("Agent flow: Build deck", "custom connector · save · share link"), "pp"))
    + cluster("az", "Azure", "azure",
        n("fn", b("Azure Function /build-deck", "validate · similarity · python-pptx · brand check"), "azure")
        + n("img", b("Image model (optional)", "Azure OpenAI, illustrations only"), "cs"))
    + n("rules", b("brand_rules.json", "4 templates · fonts · colours"), "doc")
    + n("deck", b(".pptx in OneDrive / SharePoint", "Sources slide · notes with citations"), "doc")
    + """  emp -> agent [label="describe the deck"];
  agent -> sp [label="delegated search"]; agent -> cf; agent -> web [style=dashed];
  agent -> ok [label="outline + sources"]; ok -> flow [label="plan JSON"];
  flow -> fn [label="Entra-secured"]; rules -> fn [style=dotted]; fn -> img [style=dashed];
  fn -> flow [label="file + quality report", style=dashed]; flow -> deck; deck -> emp [label="link", style=dashed];
"""
)
render("day-65-stage-presentation-agent", "Day 65 · STAGE — Search sources, Template, Assemble, Ground-check, Export",
       "Copilot Studio presentation agent: permission-aware research, approved outline, branded and cited .pptx", body)
