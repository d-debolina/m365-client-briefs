"""Redraw the Day 67 HAIL architecture with the shared series styling."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from diagrams import n, b, cluster, render

body = (
    n("brk", b("Broker", "signs in, reads, ticks, sends"), "user")
    + cluster("az", "Azure", "azure",
        n("page", b("HAIL page (App Service)", "preview · approve · paced sending"), "azure")
        + n("entra", b("Microsoft Entra ID", "delegated scopes, broker's own token"), "azure")
        + n("log", b("Send log + opt-outs", "message IDs, never sent twice"), "azure"))
    + cluster("gr", "Microsoft Graph", "m365",
        n("ten", b("Find tenant by domain", "is it a Microsoft 365 organisation?"), "m365")
        + n("chat", b("Create chat · send message", "max 1 message per second"), "m365")
        + n("mail", b("Send mail", "fallback"), "m365"))
    + n("list", b("Contact list (CSV / Excel)", "work email · interest · position"), "doc")
    + cluster("ext", "Their organisation", "m365",
        n("teams", b("Contact in Teams", "external access on? Accept or block"), "user")
        + n("inbox", b("Contact's mailbox"), "user"))
    + """  brk -> page [label="ticks messages"]; list -> page [label="contacts"];
  page -> entra [label="sign-in", dir=both]; page -> ten [label="1 resolve"]; page -> chat [label="2 approved"];
  page -> mail [label="2 no Teams", style=dashed]; page -> log [label="3 log"];
  chat -> teams [label="message request"]; mail -> inbox;
  teams -> log [label="STOP", style=dotted, constraint=false];
""")
render("day-67-hail-teams-external-messages", "Day 67 · HAIL — Human-approved, Addressed, In Graph, Logged",
       "Personal Teams messages to people in other organisations, with supported APIs only", body)
