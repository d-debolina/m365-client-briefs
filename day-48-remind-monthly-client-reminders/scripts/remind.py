"""REMIND helper: validate the client register and plan (dry-run) one month's reminder run.

    python scripts/remind.py validate
    python scripts/remind.py plan --period 2027-02 [--test-to test@contoso.example]

`plan` does offline what the Power Automate flow does in the tenant:
filter active clients that are due, skip RunKeys already in the send log, pick a template,
fill the placeholders, and count recipients, minutes and flow actions against the limits.
It writes out/batch-<period>.json and docs/preview-<period>.md for the approver.
"""
import argparse, calendar, csv, datetime as dt, json, math, pathlib, re, sys

HERE = pathlib.Path(__file__).resolve().parents[1]
DATA, OUT, DOCS = HERE / "data", HERE / "out", HERE / "docs"
EMAIL = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")

# Limits checked on Microsoft Learn, Dec 2026 (re-check before quoting)
MSG_PER_MIN = 30           # Exchange Online message rate limit per mailbox
RECIPIENTS_PER_DAY = 10_000  # Exchange Online recipient rate limit (counted for the sending delegate)
ACTIONS_PER_DAY = 6_000    # Power Automate actions / 24 h for a Microsoft 365 (seeded) licence after the transition period
ACTIONS_PER_EMAIL = 5      # claim log row + scope + send + scope + update log row (see flow/flow-design.md)
RUN_OVERHEAD = 40          # trigger, list rows, filter/select, approval, summary, etc.


def read(name):
    with open(DATA / name, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def split_cc(value):
    return [p.strip() for p in (value or "").split(";") if p.strip()]


def validate(clients, templates):
    """Return a list of (ClientID, problem) tuples. An empty list means the register is clean."""
    issues, seen = [], set()
    keys = {t["TemplateKey"] for t in templates if t["Active"] == "Yes"}
    for c in clients:
        cid = c["ClientID"]
        if not EMAIL.match(c["ToEmail"] or ""):
            issues.append((cid, f"invalid or missing To address: '{c['ToEmail']}'"))
        if "," in (c["CcEmails"] or ""):
            issues.append((cid, "CC list uses commas – use semicolons"))
        for cc in split_cc(c["CcEmails"].replace(",", ";")):
            if not EMAIL.match(cc):
                issues.append((cid, f"invalid CC address: '{cc}'"))
        if f"{c['Country']}|{c['ReturnType']}" not in keys:
            issues.append((cid, f"no active template for {c['Country']} / {c['ReturnType']}"))
        k = (cid, c["ReturnType"])
        if k in seen:
            issues.append((cid, f"duplicate row for {c['ReturnType']}"))
        seen.add(k)
    return issues


def period_info(period, freq):
    """Which filing period a reminder sent in `period` (YYYY-MM) is about, or None if not due."""
    y, m = map(int, period.split("-"))
    first = dt.date(y, m, 1)
    if freq == "Monthly":
        prev = first - dt.timedelta(days=1)
        return prev.strftime("%B %Y")
    if freq == "Quarterly" and m in (1, 4, 7, 10):
        prev = first - dt.timedelta(days=1)
        q = (prev.month - 1) // 3 + 1
        return f"Q{q} {prev.year}"
    return None


def fill(text, values):
    for k, v in values.items():
        text = text.replace("{{" + k + "}}", str(v))
    return text


def plan(clients, templates, log, period, test_to=None):
    y, m = map(int, period.split("-"))
    tmpl = {t["TemplateKey"]: t for t in templates if t["Active"] == "Yes"}
    done = {r["RunKey"] for r in log if r["Status"] in ("Sent", "Queued")}
    bad = {cid for cid, _ in validate(clients, templates)}
    batch, skipped = [], {"inactive": 0, "not due": 0, "already sent": 0, "needs fixing": 0}
    for c in clients:
        if c["Active"] != "Yes":
            skipped["inactive"] += 1; continue
        about = period_info(period, c["Frequency"])
        if not about:
            skipped["not due"] += 1; continue
        key = f"{c['ClientID']}-{c['ReturnType']}-{period}"
        if key in done:
            skipped["already sent"] += 1; continue
        if c["ClientID"] in bad:
            skipped["needs fixing"] += 1; continue
        done.add(key)  # the same key twice in one run is sent once
        due = dt.date(y, m, min(int(c["DueDay"]), calendar.monthrange(y, m)[1]))
        vals = {"ClientName": c["ClientName"], "ReturnType": c["ReturnType"], "Period": about,
                "DueDate": due.strftime("%d %b %Y"), "DocsBy": (due - dt.timedelta(days=5)).strftime("%d %b %Y"),
                "RunKey": key}
        t = tmpl[f"{c['Country']}|{c['ReturnType']}"]
        to, cc = c["ToEmail"], split_cc(c["CcEmails"])
        batch.append({"RunKey": key, "ClientID": c["ClientID"], "TemplateKey": t["TemplateKey"],
                      "To": test_to or to, "Cc": [] if test_to else cc,
                      "Subject": fill(t["Subject"], vals), "BodyHtml": fill(t["BodyHtml"], vals)})
    recipients = sum(1 + len(b["Cc"]) for b in batch)
    actions = len(batch) * ACTIONS_PER_EMAIL + RUN_OVERHEAD
    stats = {"period": period, "emails": len(batch), "recipients": recipients,
             "min_minutes": math.ceil(len(batch) / MSG_PER_MIN), "flow_actions": actions,
             "recipient_limit_ok": recipients <= RECIPIENTS_PER_DAY, "action_limit_ok": actions <= ACTIONS_PER_DAY,
             "skipped": skipped, "test_mode": bool(test_to)}
    return batch, stats


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["validate", "plan"])
    ap.add_argument("--period", default="2027-02")
    ap.add_argument("--test-to")
    a = ap.parse_args(argv)
    clients, templates = read("clients.csv"), read("templates.csv")
    if a.cmd == "validate":
        issues = validate(clients, templates)
        for cid, p in issues:
            print(f"{cid}: {p}")
        print(f"{len(clients)} rows checked, {len(issues)} issue(s)")
        return 1 if issues else 0
    batch, stats = plan(clients, templates, read("send_log.csv"), a.period, a.test_to)
    OUT.mkdir(exist_ok=True)
    (OUT / f"batch-{a.period}.json").write_text(json.dumps(batch, indent=1), encoding="utf-8")
    by_t = {}
    for b in batch:
        by_t[b["TemplateKey"]] = by_t.get(b["TemplateKey"], 0) + 1
    lines = [f"# REMIND preview – {a.period}", "",
             f"- Emails to send: **{stats['emails']}** ({stats['recipients']} recipients incl. CC)",
             f"- Skipped: " + ", ".join(f"{k} {v}" for k, v in stats["skipped"].items()),
             f"- At 30 messages/minute this takes at least **{stats['min_minutes']} minutes**",
             f"- Estimated flow actions: **{stats['flow_actions']}** (limit used here: {ACTIONS_PER_DAY}/24 h) – "
             + ("OK" if stats["action_limit_ok"] else "**OVER – split the run**"),
             f"- Test mode: {'ON – everything goes to ' + a.test_to if a.test_to else 'off'}", "",
             "## Emails per template", ""] + [f"- {k}: {v}" for k, v in sorted(by_t.items())] + ["", "## First 3 emails", ""]
    for b in batch[:3]:
        lines += [f"**To:** {b['To']}  ", f"**Cc:** {'; '.join(b['Cc']) or '–'}  ", f"**Subject:** {b['Subject']}", "",
                  re.sub(r"<[^>]+>", " ", b["BodyHtml"]).replace("  ", " ").strip(), "", "---", ""]
    (DOCS / f"preview-{a.period}.md").write_text("\n".join(lines), encoding="utf-8")
    print(json.dumps(stats, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
