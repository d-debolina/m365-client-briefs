"""ROUTE teaching model: the same rules the Power Automate flow follows, in plain Python.

It reads the fictional emails in data/emails/, takes the extraction from data/prompt-outputs.json
(the JSON shape the AI prompt returns), and creates or updates leads exactly once per email.

    python scripts/route.py          # process all emails, write out/leads.csv and out/run-log.md
"""
import csv, json, pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
STATUS_ORDER = ["Nieuw", "Offerte verstuurd", "Bevestigd"]   # New, Proposal sent, Confirmed
REVIEW_BELOW = 0.75                                          # low-confidence extractions get a review flag
FIELDS = ["LeadId", "Klantnaam", "Bedrijf", "E-mail", "Telefoon", "Taal", "Activiteit", "Tourdatum",
          "AantalPersonen", "Offertebedrag", "Status", "Controleren", "GesprekIds", "Notities"]


def load():
    emails = [json.loads(p.read_text()) for p in sorted((ROOT / "data" / "emails").glob("*.json"))]
    emails.sort(key=lambda e: (e["receivedDateTime"], e["id"]))
    outputs = json.loads((ROOT / "data" / "prompt-outputs.json").read_text())
    return emails, outputs


def find_lead(leads, email, ext):
    """1) same Outlook conversation, 2) same customer email + same tour date. Never match on name alone."""
    for lead in leads:
        if email["conversationId"] in lead["GesprekIds"]:
            return lead, "conversation"
    if ext.get("email") and ext.get("tour_date"):
        for lead in leads:
            if lead["E-mail"].lower() == ext["email"].lower() and lead["Tourdatum"] == ext["tour_date"]:
                return lead, "email+date"
    return None, None


def advance(lead, new_status):
    """Status only moves forward: a late 'proposal sent' never undoes a confirmation."""
    if STATUS_ORDER.index(new_status) > STATUS_ORDER.index(lead["Status"]):
        lead["Status"] = new_status
        return True
    return False


def new_lead(leads, email, ext, status):
    lead = {
        "LeadId": f"L-{len(leads) + 1:03d}", "Klantnaam": ext.get("customer_name") or "",
        "Bedrijf": ext.get("company") or "", "E-mail": ext.get("email") or email["from"],
        "Telefoon": ext.get("phone") or "", "Taal": (ext.get("language") or "").upper(),
        "Activiteit": ext.get("activity") or "", "Tourdatum": ext.get("tour_date") or "",
        "AantalPersonen": ext.get("group_size") or "", "Offertebedrag": ext.get("quote_amount") or "",
        "Status": status, "Controleren": "", "GesprekIds": [email["conversationId"]], "Notities": [],
    }
    leads.append(lead)
    return lead


def process(emails, outputs):
    leads, processed, log = [], set(), []
    for email in emails:
        mid = email["internetMessageId"]
        # Step 1 of the flow: try to add the message id to the 'Verwerkte e-mails' list (unique column).
        if mid in processed:
            log.append((email["id"], "skipped", "already processed (same Internet Message ID)"))
            continue
        processed.add(mid)
        ext = outputs.get(email["id"]) or {"intent": "not_an_enquiry", "confidence": 0}
        intent = ext["intent"]
        if intent == "not_an_enquiry":
            log.append((email["id"], "ignored", "not an enquiry"))
            continue
        lead, how = find_lead(leads, email, ext)
        if intent == "new_enquiry":
            if lead:
                lead["Notities"].append(f"{email['id']}: follow-up enquiry")
                action = f"updated {lead['LeadId']} (matched by {how})"
            else:
                lead = new_lead(leads, email, ext, "Nieuw")
                action = f"created {lead['LeadId']}"
        elif intent == "proposal_sent":
            if not lead:
                lead = new_lead(leads, email, ext, "Nieuw")
                lead["Controleren"] = "Ja"
                lead["Notities"].append(f"{email['id']}: proposal found without an enquiry")
            moved = advance(lead, "Offerte verstuurd")
            if ext.get("quote_amount"):
                lead["Offertebedrag"] = ext["quote_amount"]
            action = f"{lead['LeadId']} → Offerte verstuurd" if moved else f"{lead['LeadId']} amount updated, status kept"
        elif intent == "booking_confirmed":
            if not lead:
                lead = new_lead(leads, email, ext, "Nieuw")
                lead["Controleren"] = "Ja"
                lead["Notities"].append(f"{email['id']}: confirmation without a known lead")
            moved = advance(lead, "Bevestigd")
            action = f"{lead['LeadId']} → Bevestigd" if moved else f"{lead['LeadId']} already {lead['Status']}"
        elif intent == "change_request":
            if not lead:
                lead = new_lead(leads, email, ext, "Nieuw")
                lead["Controleren"] = "Ja"
            old = lead["AantalPersonen"]
            if ext.get("group_size") and ext["group_size"] != old:
                lead["AantalPersonen"] = ext["group_size"]
                lead["Notities"].append(f"{email['id']}: group size {old} → {ext['group_size']}")
            action = f"updated {lead['LeadId']} (matched by {how or 'new'})"
        else:
            log.append((email["id"], "ignored", f"unknown intent {intent}"))
            continue
        if email["conversationId"] not in lead["GesprekIds"]:
            lead["GesprekIds"].append(email["conversationId"])
        if ext.get("confidence", 0) < REVIEW_BELOW:
            lead["Controleren"] = "Ja"
        log.append((email["id"], intent, action))
    return leads, log


def write(leads, log):
    out = ROOT / "out"
    out.mkdir(exist_ok=True)
    with (out / "leads.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        for lead in leads:
            row = dict(lead, GesprekIds=";".join(lead["GesprekIds"]), Notities=" | ".join(lead["Notities"]))
            w.writerow(row)
    lines = ["# ROUTE run log (fictional data)", "", "| Email | Intent / result | Action |", "|---|---|---|"]
    lines += [f"| {a} | {b} | {c} |" for a, b, c in log]
    (out / "run-log.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    emails, outputs = load()
    leads, log = process(emails, outputs)
    write(leads, log)
    for row in log:
        print(" · ".join(row))
    print(f"\n{len(leads)} leads, {sum(1 for r in log if r[1] == 'skipped')} duplicate skipped")
