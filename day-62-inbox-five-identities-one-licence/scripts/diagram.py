"""Redraw the Day 62 INBOX architecture with the shared series styling (tools/diagrams.py)."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from diagrams import n, b, cluster, render

body = (
    n("broker", b("Broker", "the only licensed user"), "user")
    + n("contacts", b("Opted-in contacts", "buyers · sellers · listing alerts"), "user")
    + cluster("ai", "AI assistant", "cs",
        n("chat", b("ChatGPT + Outlook app", "delegated Microsoft permissions<br/>chats and scheduled tasks"), "cs"))
    + cluster("entra", "Microsoft Entra ID", "azure",
        n("consent", b("Admin consent", "Graph mail permissions incl. shared mailboxes<br/>review, approve once, revoke any time"), "azure"))
    + cluster("exo", "Exchange Online (one tenant, custom domain)", "m365",
        n("own", b("maya.lee@", "Exchange Online Plan 1 · 50 GB"), "m365")
        + n("shared", b("4 shared mailboxes", "listings@ · buyers@ · sellers@ · followup@<br/>no licence &lt; 50 GB · sign-in blocked"), "m365")
        + n("perm", b("Full Access + Send As", "granted to maya.lee@ only"), "m365"))
    + cluster("dns", "Domain registrar DNS", "doc",
        n("rec", b("MX · SPF · DKIM × 2 · DMARC", "p=none → quarantine → reject"), "doc"))
    + n("twin", b("inbox.py", "design · DNS · send budget · bounce triage"), "doc")
    + """  broker -> chat [label="asks"]; chat -> consent [label="token", dir=both];
  chat -> own [label="read · draft · send"]; chat -> shared [label="send as / read"];
  perm -> shared [style=dotted]; own -> perm [style=dotted, label="delegate"];
  shared -> contacts [label="signed mail"]; contacts -> shared [label="replies · bounces", style=dashed];
  rec -> shared [label="authenticates", style=dotted];
  twin -> shared [label="check before go-live", style=dotted];
"""
)

if __name__ == "__main__":
    render("day-62-inbox-five-identities-one-licence",
           "Day 62 · INBOX — Identities, No extra licences, Bridged to AI, Outbound-signed, eXit-ready",
           "Five sending identities on one Exchange Online licence, connected to an AI assistant", body)
