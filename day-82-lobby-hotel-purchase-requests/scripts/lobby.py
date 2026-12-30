"""LOBBY rules model: the same decisions the Power Automate flows make, so you can test them before you build.

python scripts/lobby.py  ->  out/intake.csv, out/briefing.md, out/tables-post.md
"""
import csv, json, pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
D, OUT = ROOT / "data", ROOT / "out"


def load(name):
    with open(D / name, newline="") as f:
        return list(csv.DictReader(f))


def classify(email, suppliers, seen_ids):
    """Return (action, supplier_or_None, reason) for one incoming email."""
    if email["InternetMessageId"] in seen_ids:
        return "skip", None, "duplicate: message already processed"
    att = email["Attachment"].lower()
    if not att:
        return "review", None, "no attachment"
    if not att.endswith(".pdf"):
        return "review", None, "attachment is not a PDF"
    domain = email["From"].split("@")[-1].lower()
    sup = next((s for s in suppliers if s["EmailDomain"].lower() == domain), None)
    if sup is None:
        return "review", None, "unknown supplier domain"
    return "approve", sup, "ok"


def approvers_for(department, amount, approvers):
    """First approver from the department; second approver above the department threshold."""
    row = next((a for a in approvers if a["Department"] == department), None)
    if row is None:
        return []
    steps = [row["Approver"]]
    if amount is not None and float(amount) > float(row["SecondApprovalAbove"]):
        steps.append(row["SecondApprover"])
    return steps


def reference(year, item_id):
    """Reference number from the list item ID, so it is unique without a counter list: PR-2027-00042."""
    return f"PR-{year}-{int(item_id):05d}"


def folder(year, supplier_name, month):
    return f"Purchase Requests/Approved/{year}/{month:02d}/{supplier_name}"


def briefing(events, date):
    today = [e for e in events if e["Date"] == date]
    if not today:
        return f"**Events {date}**\n\nNo events booked."
    lines = [f"**Events {date}**", ""]
    for e in sorted(today, key=lambda e: e["Start"]):
        lines.append(f"- {e['Start']}–{e['End']} · {e['Event']} · {e['Room']} · in charge: {e['InCharge']} "
                     f"({e['Phone']}), on site {e['OnSiteFrom']}–{e['OnSiteTo']}")
    return "\n".join(lines)


def tables_post(snapshot, large_from=6):
    t = snapshot["tables"]
    booked = sum(1 for x in t if x["booked"])
    large = [x for x in t if x["seats"] >= large_from]
    large_free = [x["table"] + f" ({x['seats']})" for x in large if not x["booked"]]
    return (f"**Restaurant {snapshot['date']} · {snapshot['taken_at'][11:16]}**\n\n"
            f"- Tables booked: {booked} of {len(t)} · available: {len(t) - booked}\n"
            f"- Large tables ({large_from}+ seats) free: {', '.join(large_free) if large_free else 'none'}")


def main():
    sup, appr, mails = load("suppliers.csv"), load("approvers.csv"), load("incoming-emails.csv")
    OUT.mkdir(exist_ok=True)
    seen, item_id, rows = set(), 0, []
    for m in mails:
        action, s, reason = classify(m, sup, seen)
        seen.add(m["InternetMessageId"])
        ref, steps = "", []
        if action != "skip":
            item_id += 1
        if action == "approve":
            steps = approvers_for(s["Department"], m["AmountOnPdf"] or None, appr)
            ref = reference(m["Received"][:4], item_id)
        rows.append({"InternetMessageId": m["InternetMessageId"], "Action": action, "Reason": reason,
                     "Supplier": s["Name"] if s else "", "Approvers": " → ".join(steps), "Reference (if approved)": ref})
    with open(OUT / "intake.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    (OUT / "briefing.md").write_text(briefing(load("events.csv"), "2027-01-05") + "\n")
    (OUT / "tables-post.md").write_text(tables_post(json.loads((D / "reservations-snapshot.json").read_text())) + "\n")
    counts = {a: sum(r["Action"] == a for r in rows) for a in ("approve", "review", "skip")}
    print("intake:", counts)


if __name__ == "__main__":
    main()
