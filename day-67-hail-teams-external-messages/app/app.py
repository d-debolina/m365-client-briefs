"""HAIL page: preview, tick, send. Runs in dry-run mode unless HAIL_LIVE=1.

Local:  python app/app.py  -> http://127.0.0.1:5000
Azure:  App Service with built-in Microsoft Entra sign-in; the user's Graph token arrives in X-MS-TOKEN-AAD-ACCESS-TOKEN.
"""
import csv, os, pathlib, sys
from flask import Flask, abort, redirect, render_template, request, session
from secrets import compare_digest, token_hex

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import hail

LIVE = os.environ.get("HAIL_LIVE") == "1"
LOG = pathlib.Path(os.environ.get("HAIL_LOG", ROOT / "out" / "app-send-log.csv"))   # production: Azure Table storage
FIELDS = ["message_id", "contact_id", "channel", "graph_id", "result"]
app = Flask(__name__)
app.secret_key = os.environ.get("HAIL_SECRET") or token_hex(32)

def graph():
    if not LIVE:
        return hail.MockGraph()
    token = request.headers.get("X-MS-TOKEN-AAD-ACCESS-TOKEN") or abort(401)
    from graph_client import Graph
    return Graph(token)

def read_log():
    return list(csv.DictReader(open(LOG, encoding="utf-8"))) if LOG.exists() else []

class FileLog(list):
    """Writes every result to disk the moment it happens, so a crash halfway can't cause a second send."""
    def append(self, row):
        super().append(row)
        LOG.parent.mkdir(exist_ok=True)
        new = not LOG.exists()
        with open(LOG, "a", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=FIELDS)
            if new:
                w.writeheader()
            w.writerow(row)

def plan_for(g):
    rows = hail.resolve(hail.read("contacts.csv"), g, hail.read("opt_outs.csv"))
    return hail.build_plan(rows, (hail.DATA / "template.txt").read_text(), hail.read("vessels.csv"))

@app.get("/")
def index():
    session.setdefault("csrf", token_hex(16))
    sent = {l["message_id"] for l in read_log() if l["result"] == "sent"}
    return render_template("index.html", plan=plan_for(graph()), sent=sent, live=LIVE, csrf=session["csrf"], limit=hail.MAX_PER_RUN)

@app.post("/send")
def send():
    if not compare_digest(request.form.get("csrf", ""), session.get("csrf", "-")):
        abort(400)
    g, ticked = graph(), set(request.form.getlist("approve"))
    plan, log = plan_for(g), FileLog(read_log())
    for m in plan:
        m["approved"] = "yes" if m["message_id"] in ticked else "no"
    hail.send(plan, g, log, hail.read("opt_outs.csv"), **({} if LIVE else {"sleep": lambda s: None}))
    return redirect("/")

if __name__ == "__main__":
    app.run(debug=False)
