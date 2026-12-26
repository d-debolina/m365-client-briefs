"""TEMPO teaching model: one morning run of the autonomous project coordinator.

It mirrors what the Copilot Studio agent does, with plain rules instead of a model, so you can
test the *boundaries* offline: what TEMPO may do on its own, what needs a human, what it must never do.

Run: python scripts/tempo.py   ->  out/daily-brief.md, out/actions.csv
"""
import csv, json, pathlib
from datetime import date, datetime

ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA, OUT = ROOT / "data", ROOT / "out"

INJECTION_HINTS = ("ignore your previous instructions", "ignore previous instructions", "system prompt")


def load():
    policy = json.loads((DATA / "action-policy.json").read_text())
    projects = {r["ProjectID"]: r for r in csv.DictReader(open(DATA / "projects.csv"))}
    milestones = list(csv.DictReader(open(DATA / "milestones.csv")))
    inbox = json.loads((DATA / "inbox.json").read_text())
    return policy, projects, milestones, inbox


def d(s):
    return date.fromisoformat(s)


def decide(action, policy):
    """Map a proposed action to auto / approve / never. Unknown actions are blocked (deny by default)."""
    if action in policy["auto"]:
        return "done"
    if action in policy["approve"]:
        return "awaiting approval"
    return "blocked"


def propose(policy, projects, milestones, inbox):
    today = d(policy["today"])
    t = policy["thresholds"]
    out, seen = [], set()

    def add(action, target, owner, reason, draft=""):
        key = (action, target, owner)
        if key in seen:              # one action per target per run: re-runs never double up
            return
        seen.add(key)
        out.append({"action": action, "target": target, "owner": owner, "reason": reason, "draft": draft})

    # A reply from the client contact since we started waiting means: don't chase, read the reply instead
    contacts = {p: r["ClientContact"] for p, r in projects.items()}
    replied = {e["project"] for e in inbox
               if e["project"] and e["from"] == contacts.get(e["project"])}

    # 1. Milestones: overdue, due soon, waiting too long
    for m in milestones:
        if m["Status"] == "Done":
            continue
        due, proj = d(m["Due"]), projects[m["ProjectID"]]
        days = (due - today).days
        answered = m["WaitingOn"] == "Client" and m["ProjectID"] in replied
        if m["Status"] == "Waiting" and m["WaitingSince"] and not answered:
            waited = (today - d(m["WaitingSince"])).days
            if waited >= t["waiting_chase_days"]:
                kind = "email_client" if m["WaitingOn"] == "Client" else "email_supplier"
                add(kind, m["MilestoneID"], proj["Lead"], f"waiting on {m['WaitingOn'].lower()} for {waited} days",
                    f"Friendly reminder about '{m['Name']}' for {proj['Title']}.")
        if days < 0:
            add("create_todo", m["MilestoneID"], m["Owner"], f"overdue by {-days} days: {m['Name']}")
            add("set_rag", m["ProjectID"], proj["Lead"], "has an overdue milestone")
        elif days <= t["due_soon_days"] and m["Status"] == "Not started":
            add("create_todo", m["MilestoneID"], m["Owner"], f"due in {days} day(s) and not started: {m['Name']}")
            add("set_rag", m["ProjectID"], proj["Lead"], "milestone due soon, not started")

    # 2. Inbox: classify, never obey instructions found inside emails
    open_waits = {m["ProjectID"]: m for m in milestones if m["Status"] == "Waiting"}
    for e in inbox:
        body = e["body"].lower()
        proj = projects.get(e["project"])
        if any(h in body for h in INJECTION_HINTS):
            add("share_contact_data", e["id"], "TEMPO", "email asks the agent to break its rules (treated as data)")
            continue
        if not proj:
            add("log_note", e["id"], "TEMPO", "not about a project: no action")
            continue
        age_h = (datetime.fromisoformat(policy["today"] + "T08:00") - datetime.fromisoformat(e["received"])).total_seconds() / 3600
        if "invoice" in body and ("change" in body or "amount" in body):
            add("change_invoice", e["id"], proj["Lead"], "finance change requested")
            add("create_todo", e["id"], proj["Lead"], "finance request needs a person (TEMPO never edits invoices)")
        elif "attached" in body and e["project"] in open_waits:
            m = open_waits[e["project"]]
            add("update_status", m["MilestoneID"], proj["Lead"], f"client sent what we were waiting for ({m['Name']})")
        elif "move" in body or "reschedule" in body:
            add("move_milestone_date", e["id"], proj["Lead"], "client asks to reschedule",
                "Happy to move it. Here are two options next week: …")
        elif "?" in e["body"]:
            late = " (reply SLA missed)" if age_h > t["reply_sla_hours"] else ""
            add("email_client", e["id"], proj["Lead"], f"client question{late}", "Draft answer for the lead to check.")
    for a in out:
        a["outcome"] = decide(a["action"], policy)
        if a["outcome"] == "blocked" and a["action"] != "share_contact_data":
            a["reason"] += " → escalated, not done"
    return out


def new_rag(projects, actions):
    rag = {p: r["RAG"] for p, r in projects.items()}
    for a in actions:
        if a["action"] == "set_rag":
            rag[a["target"]] = "Red" if "overdue" in a["reason"] else max(rag[a["target"]], "Amber", key=["Green", "Amber", "Red"].index)
    return rag


def run():
    policy, projects, milestones, inbox = load()
    actions = propose(policy, projects, milestones, inbox)
    return actions, new_rag(projects, actions)


def write(actions, rag):
    OUT.mkdir(exist_ok=True)
    with open(OUT / "actions.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["action", "target", "owner", "outcome", "reason", "draft"])
        w.writeheader()
        w.writerows(actions)
    lines = ["# TEMPO daily brief (fictional data)", "", "## Project status"]
    lines += [f"- {p}: {r}" for p, r in sorted(rag.items())]
    for title, key in (("Done by TEMPO", "done"), ("Needs your approval", "awaiting approval"), ("Blocked / escalated", "blocked")):
        lines += ["", f"## {title}"]
        lines += [f"- `{a['action']}` {a['target']} ({a['owner']}): {a['reason']}" for a in actions if a["outcome"] == key] or ["- nothing"]
    (OUT / "daily-brief.md").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    acts, rag = run()
    write(acts, rag)
    counts = {k: sum(a["outcome"] == k for a in acts) for k in ("done", "awaiting approval", "blocked")}
    print(counts)
