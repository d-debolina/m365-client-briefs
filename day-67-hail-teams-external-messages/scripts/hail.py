"""HAIL: resolve external contacts, prepare messages a person approves, send slowly, log everything.

python scripts/hail.py            -> feasibility report, message plan and a dry-run send, all offline
"""
import csv, hashlib, json, pathlib, time

ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA, OUT = ROOT / "data", ROOT / "out"
MIN_GAP_SECONDS = 2          # Graph allows 1 chat message per second per user; stay well below it
MAX_PER_RUN = 25             # small batches a person can really read

def read(name):
    with open(DATA / name, encoding="utf-8") as f:
        return list(csv.DictReader(f))

class MockGraph:
    """Answers like Microsoft Graph would, from data/mock_graph.json. Never touches the network."""
    def __init__(self):
        self.m, self.sent = json.loads((DATA / "mock_graph.json").read_text()), []
    def find_tenant(self, domain):
        return self.m["tenants"].get(domain)
    def create_chat(self, email, tenant_id):
        domain = email.split("@")[1]
        if domain in self.m["chat_blocked"]:
            return None, self.m["chat_blocked"][domain]
        if email in self.m["address_not_found"]:
            return None, "address isn't a Teams user"
        return "19:mock-" + hashlib.sha1(email.encode()).hexdigest()[:8], "chat ready"
    def send_chat(self, chat_id, text):
        self.sent.append((chat_id, text)); return f"mock-msg-{len(self.sent):03d}"
    def send_mail(self, email, subject, text):
        self.sent.append((email, text)); return f"mock-mail-{len(self.sent):03d}"

def clean(email):
    return email.strip().lower()

def resolve(contacts, graph, opt_outs):
    """Milestone 1: who can we really reach, and how do we know?"""
    stop, seen, rows = {clean(o["work_email"]) for o in opt_outs}, set(), []
    for c in contacts:
        email, row = clean(c["work_email"]), dict(c, channel="none", chat_id="", reason="")
        row["work_email"] = email
        if not email:
            row["reason"] = "no work email: ask the contact, don't guess"
        elif email in seen:
            row["reason"] = "duplicate contact"
        elif email in stop:
            row["reason"] = "opted out"
        else:
            tenant = graph.find_tenant(email.split("@")[1])
            if tenant is None:
                row.update(channel="email", reason="domain isn't a Microsoft 365 organisation")
            else:
                chat_id, why = graph.create_chat(email, tenant)
                row.update(channel="teams" if chat_id else "email", chat_id=chat_id or "", reason=why)
        if email:
            seen.add(email)
        rows.append(row)
    return rows

def feasibility(rows):
    groups = {}
    for r in rows:
        if r["reason"] == "duplicate contact":
            continue
        g = groups.setdefault(r["source_group"], {"contacts": 0, "teams": 0, "email": 0})
        g["contacts"] += 1
        if r["channel"] != "none":
            g[r["channel"]] += 1
    return groups

def message_id(contact_id, text):
    """Same contact + same text = same ID, so a second click never sends twice."""
    return hashlib.sha256(f"{contact_id}|{text}".encode()).hexdigest()[:12]

def build_plan(rows, template, vessels):
    by_size, plan = {v["size"]: v["vessel"] for v in vessels}, []
    for r in rows:
        if r["channel"] == "none" or r["interest"] not in by_size:
            continue
        text = template.format(first_name=r["display_name"].split()[0], vessel=by_size[r["interest"]],
                               interest=r["interest"], open_position=r["open_position"]).strip()
        plan.append({"message_id": message_id(r["contact_id"], text), "contact_id": r["contact_id"], "name": r["display_name"],
                     "channel": r["channel"], "chat_id": r["chat_id"], "email": r["work_email"], "text": text, "approved": "no"})
    return plan

def send(plan, graph, log, opt_outs=(), sleep=time.sleep):
    """Send approved rows only, once each, slowly. `log` is a list of earlier log rows and grows as we send."""
    done = {l["message_id"] for l in log if l["result"] == "sent"}
    stop, count = {clean(o["work_email"]) for o in opt_outs}, 0
    for m in plan:
        if m["approved"] != "yes" or m["message_id"] in done or m["email"] in stop:
            continue
        if count == MAX_PER_RUN:
            break
        if count:
            sleep(MIN_GAP_SECONDS)
        try:
            ref = graph.send_chat(m["chat_id"], m["text"]) if m["channel"] == "teams" else graph.send_mail(m["email"], "Open vessel", m["text"])
            result = "sent"
        except Exception as e:                       # one failure never stops or repeats the rest
            ref, result = str(e)[:120], "failed"
        log.append({"message_id": m["message_id"], "contact_id": m["contact_id"], "channel": m["channel"], "graph_id": ref, "result": result})
        done.add(m["message_id"]); count += 1
    return log

def save(name, rows):
    OUT.mkdir(exist_ok=True)
    with open(OUT / name, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)

def main():
    graph, opt = MockGraph(), read("opt_outs.csv")
    rows = resolve(read("contacts.csv"), graph, opt)
    plan = build_plan(rows, (DATA / "template.txt").read_text(), read("vessels.csv"))
    groups = feasibility(rows)
    total, teams = sum(g["contacts"] for g in groups.values()), sum(g["teams"] for g in groups.values())
    lines = ["# HAIL feasibility report", "", f"**{teams} of {total} contacts ({teams / total:.0%}) can be reached in Teams.**", ""]
    lines += [f"- {name}: {g['contacts']} contacts, {g['teams']} Teams, {g['email']} email only, "
              f"{g['contacts'] - g['teams'] - g['email']} not reachable yet" for name, g in groups.items()]
    lines += ["", "## Why not", ""] + [f"- {r['contact_id']} {r['display_name']}: {r['reason']}" for r in rows if r["channel"] != "teams"]
    for m in plan[:3]:
        m["approved"] = "yes"                        # the demo 'person' approves three messages
    log = send(plan, graph, [], opt, sleep=lambda s: None)
    lines += ["", f"Plan: {len(plan)} messages prepared, {len(log)} approved and sent (dry run)."]
    save("resolution.csv", rows); save("plan.csv", plan); save("send-log.csv", log)
    (OUT / "feasibility.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))

if __name__ == "__main__":
    main()
