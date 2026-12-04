"""TRIAGE decision logic: what the Power Automate flow does with each inbound report email.
1. classify by sender + subject + attachment type (rules first; AI only for 'unknown')
2. validate the extracted JSON against the type's required fields and types
3. decide: create ticket / add note / ignore / exception (to a person)
4. build an idempotency key so a re-sent or re-processed email never creates a second ticket
5. retry policy for the Service Desk API by HTTP status
Usage: python scripts/triage.py"""
import json, pathlib, hashlib
D = pathlib.Path(__file__).resolve().parents[1] / "data"
TYPES = json.load(open(D / "report_types.json"))
CUSTOMERS = {c["customer_code"] for c in json.load(open(D / "customers.json"))}
INT_FIELDS = {"failed_items", "devices_total", "devices_missing_critical", "assigned", "purchased"}

def classify(email):
    for t in TYPES:
        if email["from"].lower() in t["senders"] and email["attachment"] in t["attachments"] \
           and any(k in email["subject"].lower() for k in t["subject_keywords"]):
            return t
    return None

def validate(t, data):
    errors = []
    for f in t["required"]:
        v = data.get(f)
        if v in (None, ""): errors.append(f"missing {f}")
        elif f in INT_FIELDS and not isinstance(v, int): errors.append(f"{f} is not a whole number")
    if data.get("customer_code") and data["customer_code"] not in CUSTOMERS:
        errors.append(f"unknown customer {data['customer_code']}")
    return errors

def idempotency_key(email, t):
    return hashlib.sha256(f"{email['message_id']}|{t['type'] if t else 'none'}".encode()).hexdigest()[:32]

def decide(email, seen):
    t = classify(email)
    if t is None:
        return {"action": "exception", "reason": "unrecognised report (send to triage queue)"}
    key = idempotency_key(email, t)
    if key in seen:
        return {"action": "skip", "reason": "already processed", "key": key}
    errs = validate(t, email["extracted"])
    if errs:
        return {"action": "exception", "reason": "; ".join(errs), "type": t["type"], "key": key}
    d = email["extracted"]
    if t["action"] == "note_only":
        return {"action": "add_note", "type": t["type"], "priority": t["priority"], "key": key}
    if t["action"] == "ticket_always":
        return {"action": "create_ticket", "type": t["type"], "priority": t["priority_from"][d["severity"]], "key": key}
    # ticket_if: the condition is a fixed rule per type, never text from the email
    hit = (t["type"] == "backup_failure" and d["result"] != "Success") or \
          (t["type"] == "patch_compliance" and d["devices_missing_critical"] > 0)
    return {"action": "create_ticket" if hit else "log_only", "type": t["type"], "priority": t["priority"], "key": key}

def retry_policy(status):
    """What the flow's HTTP action does for each Service Desk API status."""
    if status in (200, 201): return "done"
    if status == 409: return "done (duplicate key: ticket already exists)"
    if status in (429, 502, 503, 504): return "retry (exponential, 4 attempts, honour Retry-After)"
    if status in (400, 422): return "exception (bad payload: fix mapping, don't retry)"
    if status in (401, 403): return "exception + alert (connection or permission broken)"
    return "exception"

if __name__ == "__main__":
    seen, out = set(), []
    for e in json.load(open(D / "sample_emails.json")):
        r = decide(e, seen)
        if "key" in r and r["action"] != "skip": seen.add(r["key"])
        out.append({"message_id": e["message_id"], "subject": e["subject"], **r})
        print(f"{e['message_id']:<30} {r['action']:<14} {r.get('priority',''):<3} {r.get('reason','')}")
    json.dump(out, open(D / "decisions.json", "w"), indent=2)
