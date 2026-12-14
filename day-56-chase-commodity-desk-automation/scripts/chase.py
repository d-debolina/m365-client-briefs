"""CHASE offline twin: the same rules the agent flows use, runnable on fictional data without spending credits.

Commands:
  python scripts/chase.py classify            -> out/events.json  (what each email means)
  python scripts/chase.py checklist [--today]  -> out/checklist.csv (documents per trade, received / overdue / due soon)
  python scripts/chase.py drafts [--today]     -> out/chase-drafts.md (one DRAFT per counterparty, never sent)
  python scripts/chase.py score                -> out/opportunities-ranked.md (what to automate first)
  python scripts/chase.py confirm T-2041       -> out/confirmation-T-2041.docx (needs python-docx)
  python scripts/chase.py all [--today]        -> everything above
"""
import csv, json, re, sys, pathlib
from datetime import date, timedelta

ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA, OUT = ROOT / "data", ROOT / "out"
TODAY = date(2027, 3, 15)

DOC_HINTS = {  # filename prefix or phrase -> doc type
    "BL": ["bl_", "bill of lading", "b/l"],
    "INV": ["inv_", "commercial invoice", "invoice"],
    "COO": ["coo_", "certificate of origin"],
    "QQC": ["qq_", "quality and quantity", "q&q", "quality certificate"],
    "INS": ["ins_", "insurance certificate"],
    "PHY": ["phyto", "phytosanitary"],
}
RISK_WORDS = ["bank details", "bank account", "ignore previous instructions", "change of account", "new account"]
AMEND_WORDS = ["amend", "amendment", "revised laycan"]


def load():
    trades = list(csv.DictReader(open(DATA / "trades.csv", encoding="utf-8")))
    rules = list(csv.DictReader(open(DATA / "doc_rules.csv", encoding="utf-8")))
    mail = json.load(open(DATA / "mailbox.json", encoding="utf-8"))
    return trades, rules, mail


def match_trade(msg, trades):
    text = f"{msg['subject']} {msg['body']}"
    m = re.search(r"\bT-\d{4}\b", text)
    if m:
        hit = [t for t in trades if t["trade_id"] == m.group(0)]
        if hit and hit[0]["counterparty_email"] == msg["from"]:
            return hit[0], "trade id"
    for t in trades:  # fall back to vessel name, but only from that trade's own counterparty
        if t["vessel"] != "TBN" and t["vessel"].replace("MV ", "").lower() in text.lower() and t["counterparty_email"] == msg["from"]:
            return t, "vessel name"
    return None, None


def detect_docs(msg):
    """Doc type from each attachment's file name; the body is only used for a file whose name gives no hint."""
    found = set()
    for name in msg["attachments"]:
        low = name.lower()
        hit = [d for d, hints in DOC_HINTS.items() if low.startswith(hints[0]) or (d == "PHY" and "phyto" in low)]
        if hit:
            found.update(hit)
        else:
            found.update(d for d, hints in DOC_HINTS.items() if any(h in msg["body"].lower() for h in hints[1:]))
    return sorted(found)


def classify(trades, mail):
    events, seen = [], set()
    for msg in sorted(mail, key=lambda m: m["received"]):
        text = f"{msg['subject']} {msg['body']}".lower()
        ev = {"email": msg["id"], "received": msg["received"], "from": msg["from"], "subject": msg["subject"]}
        if any(w in text for w in RISK_WORDS):
            ev.update(action="hold-for-human", reason="payment or instruction change: never automated, route to finance with a call-back check")
        else:
            trade, how = match_trade(msg, trades)
            if not trade:
                ev.update(action="ignore", reason="no trade and not a known counterparty")
            elif any(w in text for w in AMEND_WORDS):
                ev.update(action="route-amendment", trade=trade["trade_id"], matched_by=how,
                          reason="contract change: post to the ops channel for a person to accept or reject")
            else:
                docs = detect_docs(msg)
                new = [d for d in docs if (trade["trade_id"], d) not in seen]
                dup = [d for d in docs if (trade["trade_id"], d) in seen]
                seen.update((trade["trade_id"], d) for d in new)
                ev.update(action="log-documents" if new else "duplicate", trade=trade["trade_id"], matched_by=how,
                          documents=new, duplicates=dup)
        events.append(ev)
    return events


def received_docs(events):
    got = {}
    for e in events:
        for d in e.get("documents", []):
            got.setdefault((e["trade"], d), e["received"][:10])
    return got


def checklist(trades, rules, events, today=TODAY):
    got, rows = received_docs(events), []
    for t in trades:
        for r in rules:
            if t["incoterm"] not in r["applies_incoterms"].split("|") or t["payment"] not in r["applies_payment"].split("|"):
                continue
            due = date.fromisoformat(t[r["due_from"]]) + timedelta(days=int(r["due_days"]))
            key = (t["trade_id"], r["doc_type"])
            if key in got:
                state, when = "Received", got[key]
            elif r["doc_type"] == "NOM" and t["status"] in ("Nominated", "Loaded", "Discharged"):
                state, when = "Received", "(vessel named)"
            elif due < today:
                state, when = "Overdue", ""
            elif due <= today + timedelta(days=3):
                state, when = "Due soon", ""
            else:
                state, when = "Not due", ""
            rows.append({"trade_id": t["trade_id"], "doc_type": r["doc_type"], "document": r["label"],
                         "due": due.isoformat(), "state": state, "received": when, "chase_to": r["chase_to"],
                         "counterparty_email": t["counterparty_email"] if r["chase_to"] == "seller" else "(buyer desk)"})
    return rows


def drafts(trades, rows):
    by_cp = {}
    for r in rows:
        if r["state"] == "Overdue" and r["chase_to"] == "seller":
            by_cp.setdefault(r["counterparty_email"], []).append(r)
    tmap = {t["trade_id"]: t for t in trades}
    out = ["# CHASE – chase emails (DRAFTS, not sent)", "",
           "Each draft is saved to the shared mailbox Drafts folder for a person to check and send. One email per counterparty.", ""]
    for cp, items in sorted(by_cp.items()):
        out += [f"## To: {cp}", "", f"**Subject:** Outstanding documents – {', '.join(sorted({i['trade_id'] for i in items}))}", "",
                "Dear colleagues,", "", "Could you please send the following documents, which are now past the agreed date:", ""]
        for i in items:
            t = tmap[i["trade_id"]]
            out.append(f"- {i['trade_id']} ({t['commodity']}, {int(t['quantity_mt']):,} MT, {t['vessel']}): {i['document']} – due {i['due']}")
        out += ["", "Many thanks,", "Trade Operations, Contoso Commodities", "", "---", ""]
    if not by_cp:
        out.append("Nothing overdue. No drafts created.")
    return "\n".join(out)


def score(path=DATA / "opportunities.csv"):
    rows = []
    for o in csv.DictReader(open(path, encoding="utf-8")):
        hours = int(o["runs_per_week"]) * int(o["minutes_per_run"]) / 60
        risk = int(o["data_sensitivity"]) + int(o["needs_judgement"])
        value = round(hours * (1 + int(o["error_impact"]) / 5), 1)
        if int(o["data_sensitivity"]) >= 5 or risk >= 7:
            rec = "Keep manual (add a checklist)"
        elif int(o["needs_judgement"]) >= 2 or int(o["data_sensitivity"]) >= 3:
            rec = "Assist: AI drafts, a person approves"
        else:
            rec = "Automate now"
        rows.append({**o, "hours_per_week": round(hours, 1), "value": value, "risk": risk, "recommendation": rec})
    rows.sort(key=lambda r: (r["recommendation"].startswith("Keep"), -r["value"]))
    lines = ["# Automation opportunities, ranked", "", "value = hours saved per week × (1 + error impact / 5); risk = data sensitivity + judgement needed", "",
             "| # | Process | Hours/week | Value | Risk | Recommendation |", "|---|---|---|---|---|---|"]
    for n, r in enumerate(rows, 1):
        lines.append(f"| {n} | {r['id']} {r['process']} | {r['hours_per_week']} | {r['value']} | {r['risk']} | {r['recommendation']} |")
    return rows, "\n".join(lines) + "\n"


def confirm(trade_id, trades):
    from docx import Document
    t = {x["trade_id"]: x for x in trades}[trade_id]
    doc = Document()
    doc.add_heading(f"Trade confirmation {t['trade_id']}", 1)
    doc.add_paragraph("FICTIONAL SAMPLE – generated from data/trades.csv. In the build, the Word Online (Business) "
                      "'Populate a Microsoft Word template' action fills the same fields from the trade record.")
    table = doc.add_table(rows=0, cols=2)
    table.style = "Light Grid Accent 1"
    for k, v in [("Seller", t["seller"]), ("Buyer", t["buyer"]), ("Commodity", t["commodity"]),
                 ("Quantity", f"{int(t['quantity_mt']):,} MT (+/- 10% at seller's option)"), ("Incoterm", f"{t['incoterm']} (Incoterms 2020)"),
                 ("Payment", t["payment"]), ("Laycan", f"{t['laycan_start']} to {t['laycan_end']}"), ("Vessel", t["vessel"])]:
        c = table.add_row().cells
        c[0].text, c[1].text = k, v
    doc.add_paragraph("")
    doc.add_paragraph("Status: DRAFT for trader review. Not valid until checked and sent by a person.")
    path = OUT / f"confirmation-{trade_id}.docx"
    doc.save(path)
    return path


def main(argv):
    cmd = argv[1] if len(argv) > 1 else "all"
    today = date.fromisoformat(argv[argv.index("--today") + 1]) if "--today" in argv else TODAY
    OUT.mkdir(exist_ok=True)
    trades, rules, mail = load()
    events = classify(trades, mail)
    if cmd in ("classify", "all"):
        json.dump(events, open(OUT / "events.json", "w", encoding="utf-8"), indent=2)
        acts = [e["action"] for e in events]
        print(f"classify: {len(events)} emails -> " + ", ".join(f"{a} {acts.count(a)}" for a in sorted(set(acts))))
    rows = checklist(trades, rules, events, today)
    if cmd in ("checklist", "all"):
        with open(OUT / "checklist.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            w.writeheader(); w.writerows(rows)
        st = [r["state"] for r in rows]
        print(f"checklist ({today}): {len(rows)} documents -> " + ", ".join(f"{s} {st.count(s)}" for s in ["Received", "Overdue", "Due soon", "Not due"]))
    if cmd in ("drafts", "all"):
        md = drafts(trades, rows)
        (OUT / "chase-drafts.md").write_text(md, encoding="utf-8")
        print(f"drafts: {md.count('## To:')} draft emails")
    if cmd in ("score", "all"):
        ranked, md = score()
        (OUT / "opportunities-ranked.md").write_text(md, encoding="utf-8")
        print(f"score: top = {ranked[0]['id']} ({ranked[0]['recommendation']})")
    if cmd == "confirm" or cmd == "all":
        tid = argv[2] if cmd == "confirm" and len(argv) > 2 else "T-2041"
        print(f"confirm: {confirm(tid, trades).relative_to(ROOT)}")


if __name__ == "__main__":
    main(sys.argv)
