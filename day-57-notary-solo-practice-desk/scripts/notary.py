"""NOTARY offline twin: test the intake rules, the dictation parser and the daily digest without a tenant.

Usage:
  python scripts/notary.py triage   [--today 2027-03-08]   -> out/new_items.csv + out/triage-log.md
  python scripts/notary.py dictate  [--today 2027-03-08]   -> out/dictation-results.csv (rule-based stand-in for the prompt)
  python scripts/notary.py digest   [--today 2027-03-08]   -> out/digest-YYYY-MM-DD.md
  python scripts/notary.py all      [--today 2027-03-08]

Standard library only. All data is fictional.
"""
import argparse, csv, datetime as dt, json, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA, OUT = ROOT / "data", ROOT / "out"
WAITING_ALERT_DAYS = 3  # "waiting on client" longer than this goes into the digest


def read_csv(name):
    with open(DATA / name, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def write_csv(path, rows, fields):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)


def add_working_days(day, n):
    """Due dates never land on a weekend."""
    while n > 0:
        day += dt.timedelta(days=1)
        if day.weekday() < 5:
            n -= 1
    while day.weekday() >= 5:
        day += dt.timedelta(days=1)
    return day


# ---------------------------------------------------------------- intake rules
def match_rule(msg, rules, clients):
    sender = msg["from"].lower()
    domain = sender.split("@")[-1]
    subject = msg["subject"].lower()
    known = {c["email"].lower() for c in clients}
    for r in sorted(rules, key=lambda r: int(r["priority"])):
        f, m = r["field"], r["match"].lower()
        hit = (
            (f == "from_domain" and domain == m)
            or (f == "from_address" and sender == m)
            or (f == "subject_contains" and m in subject)
            or (f == "known_client" and sender in known)
            or f == "default"
        )
        if hit:
            return r
    raise RuntimeError("no default rule")


def triage(today):
    rules, clients = read_csv("intake_rules.csv"), read_csv("known_clients.csv")
    by_email = {c["email"].lower(): c["client_ref"] for c in clients}
    inbox = json.loads((DATA / "inbox.json").read_text(encoding="utf-8"))
    seen, rows, log = set(), [], []
    for msg in inbox:
        # Duplicate guard 1: same message id (trigger fired twice). Guard 2: same sender + subject within 5 minutes.
        key2 = (msg["from"].lower(), msg["subject"].lower(), msg["received"][:15])
        if msg["message_id"] in seen or key2 in seen:
            log.append((msg["message_id"], "duplicate", "skipped"))
            continue
        seen.update({msg["message_id"], key2})
        r = match_rule(msg, rules, clients)
        if r["action"] == "ignore":
            log.append((msg["message_id"], r["rule_id"], "ignored – " + r["note"].split(".")[0]))
            continue
        received = dt.date.fromisoformat(msg["received"][:10])
        rows.append({
            "item_id": f"N-{len(rows) + 1:03d}",
            "title": msg["subject"][:120],
            "type": r["type"],
            "channel": r["channel"] if r["channel"] != "any" else "email",
            "client_ref": by_email.get(msg["from"].lower(), ""),
            "created": received.isoformat(),
            "due": add_working_days(received, int(r["due_days"])).isoformat(),
            "status": "Open",
            "source_message_id": msg["message_id"],
            "mailbox": msg["mailbox"],
            "rule_id": r["rule_id"],
        })
        log.append((msg["message_id"], r["rule_id"], f"created {rows[-1]['item_id']} ({r['type']})"))
    OUT.mkdir(exist_ok=True)
    write_csv(OUT / "new_items.csv", rows, list(rows[0].keys()))
    lines = ["# Triage log", "", f"Run date: {today}", "", "| Message | Rule | Result |", "|---|---|---|"]
    lines += [f"| {a} | {b} | {c} |" for a, b, c in log]
    (OUT / "triage-log.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    created = sum(1 for _, _, c in log if c.startswith("created"))
    ignored = sum(1 for _, _, c in log if c.startswith("ignored"))
    dupes = sum(1 for _, b, _ in log if b == "duplicate")
    print(f"triage: {len(inbox)} messages -> {created} created, {dupes} duplicates skipped, {ignored} ignored")
    return rows, log


# ---------------------------------------------------------------- dictation
TYPE_PATTERNS = [
    ("Deadline", r"\bdeadline\b"),
    ("Call back", r"\bcall\b.*\bback\b|\bcall back\b"),
    ("To invoice", r"^invoice\b|\bbill\b"),
    ("Offer sent", r"\boffer\b"),
    ("Missing documents", r"\bowes us\b|\bask \w+ for\b|\bdocuments?\b"),
    ("Follow-up", r"\bremind\b|\bchase\b|\bfollow up\b|\bcheck\b"),
]
WEEKDAYS = ["monday", "tuesday", "wednesday", "thursday", "friday"]
NUMBERS = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5}
DEFAULT_DUE = {"To invoice": 0, "Call back": 0}


def parse_dictation(note, today, clients):
    text = note.lower()
    kind = next((k for k, p in TYPE_PATTERNS if re.search(p, text)), "Matter task")
    due = None
    if m := re.search(r"\d{4}-\d{2}-\d{2}", text):
        due = dt.date.fromisoformat(m.group())
    elif "today" in text:
        due = today
    elif "tomorrow" in text:
        due = today + dt.timedelta(days=1)
    elif "next week" in text:
        due = today + dt.timedelta(days=7)
    elif m := re.search(r"in (\d+|one|two|three|four|five) (day|days|week|weeks)", text):
        n = int(m.group(1)) if m.group(1).isdigit() else NUMBERS[m.group(1)]
        due = today + dt.timedelta(days=n * (7 if m.group(2).startswith("week") else 1))
    else:
        for i, name in enumerate(WEEKDAYS):
            if re.search(rf"\b(by|on)? ?{name}\b", text):
                due = today + dt.timedelta(days=(i - today.weekday()) % 7 or 7)
                break
    if due is None:
        due = today + dt.timedelta(days=DEFAULT_DUE.get(kind, 1))
    client = next((c["client_ref"] for c in clients
                   if c["display_name"].split()[0].lower() in text), "")
    return {"type": kind, "due": due.isoformat(), "client_ref": client,
            "needs_review": "yes" if not client and kind not in ("Call back",) else "no"}


def dictate(today):
    clients = read_csv("known_clients.csv")
    rows, ok = [], 0
    for t in read_csv("dictation_tests.csv"):
        got = parse_dictation(t["note"], today, clients)
        exp_due = (today + dt.timedelta(days=int(t["expected_due_offset_days"]))).isoformat()
        passed = got["type"] == t["expected_type"] and got["due"] == exp_due and got["client_ref"] == t["expected_client_ref"]
        ok += passed
        rows.append({"note": t["note"], **got, "expected_type": t["expected_type"],
                     "expected_due": exp_due, "pass": "yes" if passed else "NO"})
    OUT.mkdir(exist_ok=True)
    write_csv(OUT / "dictation-results.csv", rows, list(rows[0].keys()))
    print(f"dictate: {ok}/{len(rows)} phrases parsed as expected")
    return ok, len(rows)


# ---------------------------------------------------------------- digest
def digest(today):
    items = read_csv("desk.csv")
    new = OUT / "new_items.csv"
    if new.exists():
        with open(new, newline="", encoding="utf-8") as f:
            items += list(csv.DictReader(f))
    d = lambda s: dt.date.fromisoformat(s) if s else None
    open_items = [i for i in items if i["status"] in ("Open", "Waiting")]
    overdue = [i for i in open_items if d(i["due"]) < today]
    due_today = [i for i in open_items if d(i["due"]) == today]
    waiting = [i for i in items if i["status"] == "Waiting" and i.get("last_contact")
               and (today - d(i["last_contact"])).days > WAITING_ALERT_DAYS]
    to_invoice = [i for i in items if i["status"] == "Done" and i.get("invoiced") == "No"]
    deadlines = [i for i in open_items if i["type"] == "Deadline" and 0 <= (d(i["due"]) - today).days <= 7]

    def block(title, rows, extra=lambda i: ""):
        out = [f"## {title} ({len(rows)})", ""]
        out += [f"- **{i['item_id']}** {i['title']} · {i['type']} · due {i['due']}{extra(i)}" for i in
                sorted(rows, key=lambda i: i["due"])] or ["- Nothing"]
        return out + [""]

    lines = [f"# NOTARY daily digest · {today.isoformat()}", "",
             f"{len(open_items)} open · {len(overdue)} overdue · {len(due_today)} due today · "
             f"{len(waiting)} waiting > {WAITING_ALERT_DAYS} days · {len(to_invoice)} done, not invoiced", ""]
    lines += block("⚖️ Deadlines in the next 7 days", deadlines)
    lines += block("🔴 Overdue", overdue)
    lines += block("🟡 Due today", due_today)
    lines += block(f"⏳ Waiting on someone for more than {WAITING_ALERT_DAYS} days", waiting,
                   lambda i: f" · waiting on {i['waiting_on']} since {i['last_contact']}")
    lines += block("💶 Done but not invoiced", to_invoice, lambda i: f" · done {i['done_date']}")
    OUT.mkdir(exist_ok=True)
    path = OUT / f"digest-{today.isoformat()}.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    print(f"digest: {len(overdue)} overdue, {len(due_today)} due today, {len(waiting)} waiting, "
          f"{len(to_invoice)} to invoice -> {path.relative_to(ROOT)}")
    return {"overdue": overdue, "due_today": due_today, "waiting": waiting, "to_invoice": to_invoice}


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("cmd", choices=["triage", "dictate", "digest", "all"])
    p.add_argument("--today", default="2027-03-08")
    a = p.parse_args()
    today = dt.date.fromisoformat(a.today)
    if a.cmd in ("triage", "all"):
        triage(today)
    if a.cmd in ("dictate", "all"):
        dictate(today)
    if a.cmd in ("digest", "all"):
        digest(today)
