"""INBOX offline checker: one licensed user + four shared mailboxes, ready for an AI assistant.

Runs four checks on the fictional data in ../data and writes the results to ../out:
  1. mailbox design  - one licensed delegate, shared mailboxes unlicensed (< 50 GB), sign-in blocked, Send As granted
  2. DNS records     - MX, one SPF with the Microsoft include, both DKIM selectors, a DMARC record with reports
  3. send plan       - only prospects with a consent basis; every shared-mailbox send counts against the delegate's limits
  4. inbox triage    - hard bounces and unsubscribes go to a suppression list; soft bounces and auto-replies don't

Standard library only. Limits and prices are the values checked on Microsoft Learn / microsoft.com on 18 Dec 2026.
"""
import csv, json, pathlib, re
from collections import Counter, defaultdict

ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA, OUT = ROOT / "data", ROOT / "out"

RECIPIENT_RATE_LIMIT = 10_000      # recipients per 24 h, per sending identity (sends via Send As count for the delegate)
MESSAGE_RATE_LIMIT = 30            # messages per minute
ONMICROSOFT_EXTERNAL_LIMIT = 100   # external recipients per 24 h from *.onmicrosoft.com
SHARED_UNLICENSED_GB = 50
PRICES = {"Exchange Online (Plan 1)": 4.00, "Microsoft 365 Business Basic": 7.00}  # USD per user/month, paid yearly


def read_csv(name):
    with open(DATA / name, newline="") as f:
        return list(csv.DictReader(f))


# ---------- 1. mailbox design ----------
def check_mailboxes(rows):
    issues = []
    licensed = [r for r in rows if r["licence"]]
    if len(licensed) != 1:
        issues.append(f"expected exactly 1 licensed mailbox, found {len(licensed)}")
    delegate = licensed[0]["address"] if licensed else None
    for r in rows:
        if r["type"] == "SharedMailbox":
            if r["sign_in_blocked"] != "yes":
                issues.append(f"{r['address']}: block sign-in for the shared mailbox account")
            if not r["licence"] and float(r["size_gb"]) >= SHARED_UNLICENSED_GB:
                issues.append(f"{r['address']}: over {SHARED_UNLICENSED_GB} GB needs Exchange Online (Plan 2)")
            if r["send_as_granted_to"] != delegate:
                issues.append(f"{r['address']}: grant Send As (and Full Access) to {delegate}")
    return delegate, issues


# ---------- 2. DNS ----------
def check_dns(rows, domain):
    issues = []
    by = defaultdict(list)
    for r in rows:
        by[(r["type"], r["host"])].append(r["value"])
    if not by[("MX", "@")]:
        issues.append("MX record missing")
    elif not by[("MX", "@")][0].endswith(".mail.protection.outlook.com"):
        issues.append("MX should point to <domain>.mail.protection.outlook.com")
    spf = [v for v in by[("TXT", "@")] if v.startswith("v=spf1")]
    if len(spf) != 1:
        issues.append(f"exactly one SPF record allowed, found {len(spf)}")
    elif "include:spf.protection.outlook.com" not in spf[0] or not re.search(r"[~-]all$", spf[0]):
        issues.append("SPF must include spf.protection.outlook.com and end with -all or ~all")
    for sel in ("selector1", "selector2"):
        if not by[("CNAME", f"{sel}._domainkey")]:
            issues.append(f"DKIM CNAME {sel}._domainkey missing")
    dmarc = by[("TXT", "_dmarc")]
    if not dmarc:
        issues.append("DMARC record missing")
    else:
        m = re.search(r"p=(none|quarantine|reject)", dmarc[0])
        if not m:
            issues.append("DMARC policy (p=) missing")
        if "rua=mailto:" not in dmarc[0]:
            issues.append("DMARC has no rua= address, so you will get no reports")
    if domain.endswith(".onmicrosoft.com"):
        issues.append(f"sending from *.onmicrosoft.com is capped at {ONMICROSOFT_EXTERNAL_LIMIT} external recipients a day")
    return issues


# ---------- 3. send plan ----------
def send_plan(prospects, cadence, delegate, suppressed=frozenset()):
    plan, skipped = [], []
    for p in prospects:
        if p["consent_basis"] == "none":
            skipped.append((p["prospect_id"], "no consent basis recorded"))
            continue
        if p["email"] in suppressed:
            skipped.append((p["prospect_id"], "on suppression list"))
            continue
        for c in cadence:
            sender = p["send_from"] if c["send_from"] == "segment mailbox" else c["send_from"]
            plan.append({"day": int(c["day_offset"]), "prospect_id": p["prospect_id"], "to": p["email"],
                         "send_as": sender, "counted_against": delegate, "template": c["template"]})
    per_day = Counter(r["day"] for r in plan)
    peak = max(per_day.values()) if per_day else 0
    return plan, skipped, peak


# ---------- 4. inbox triage ----------
HARD = re.compile(r"\b5\.\d\.\d+\b")
SOFT = re.compile(r"\b4\.\d\.\d+\b")
ADDR = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")


def triage(messages):
    out = []
    for m in messages:
        sender, subj, body = m["from"].lower(), m["subject"].lower(), m["body"]
        bounce_sender = sender.startswith(("postmaster@", "mailer-daemon@"))
        if bounce_sender and HARD.search(body):
            kind = "hard-bounce"
        elif bounce_sender and SOFT.search(body):
            kind = "soft-bounce"
        elif "unsubscribe" in subj or "stop sending" in body.lower():
            kind = "unsubscribe"
        elif "out of office" in subj or "automatic reply" in body.lower():
            kind = "auto-reply"
        else:
            kind = "human-reply"
        addrs = [a for a in ADDR.findall(body) if not a.lower().startswith(("postmaster@", "mailer-daemon@"))]
        target = addrs[0] if kind.endswith("bounce") and addrs else m["from"]
        out.append({"id": m["id"], "mailbox": m["mailbox"], "kind": kind, "address": target,
                    "suppress": kind in ("hard-bounce", "unsubscribe")})
    return out


def costs():
    return [
        ("A: 1 × Exchange Online (Plan 1) + 4 shared mailboxes", 1 * PRICES["Exchange Online (Plan 1)"]),
        ("B: 5 × Exchange Online (Plan 1)", 5 * PRICES["Exchange Online (Plan 1)"]),
        ("C: 5 × Microsoft 365 Business Basic", 5 * PRICES["Microsoft 365 Business Basic"]),
    ]


def run():
    OUT.mkdir(exist_ok=True)
    mailboxes = read_csv("mailboxes.csv")
    domain = mailboxes[0]["address"].split("@")[1]
    delegate, mbx_issues = check_mailboxes(mailboxes)
    dns_issues = check_dns(read_csv("dns_records.csv"), domain)
    tri = triage(json.loads((DATA / "inbox_sample.json").read_text()))
    suppressed = frozenset(t["address"] for t in tri if t["suppress"])
    plan, skipped, peak = send_plan(read_csv("prospects.csv"), read_csv("cadence.csv"), delegate, suppressed)

    with open(OUT / "send-plan.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(plan[0])); w.writeheader(); w.writerows(sorted(plan, key=lambda r: (r["day"], r["prospect_id"])))
    with open(OUT / "suppression-list.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["address", "reason", "found_in"])
        w.writerows((t["address"], t["kind"], t["mailbox"]) for t in tri if t["suppress"])
    with open(OUT / "cost-options.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["option", "usd_per_month", "usd_per_year"])
        w.writerows((o, f"{m:.2f}", f"{m*12:.2f}") for o, m in costs())

    lines = ["# INBOX readiness report", "",
             f"Domain: `{domain}` · licensed delegate: `{delegate}`", "",
             "## Mailboxes", *(f"- ❌ {i}" for i in mbx_issues), *([] if mbx_issues else ["- ✅ 1 licensed user, 4 shared mailboxes, sign-in blocked, Send As granted"]), "",
             "## DNS", *(f"- ❌ {i}" for i in dns_issues), *([] if dns_issues else ["- ✅ MX, SPF, both DKIM selectors and DMARC present"]), "",
             "## Send plan",
             f"- {len(plan)} sends planned for {len(plan)//3} prospects; {len(skipped)} prospects skipped",
             *(f"  - {pid}: {why}" for pid, why in skipped),
             f"- Peak day: {peak} recipients, all counted against `{delegate}` (limit {RECIPIENT_RATE_LIMIT:,}/24 h, {MESSAGE_RATE_LIMIT}/min)",
             "",
             "## Inbox triage", *(f"- {t['id']} ({t['mailbox'].split('@')[0]}): {t['kind']} → {t['address']}{' · suppress' if t['suppress'] else ''}" for t in tri), "",
             "## Cost options (US list, paid yearly, checked 18 Dec 2026)", *(f"- {o}: ${m:.2f}/month" for o, m in costs())]
    (OUT / "readiness-report.md").write_text("\n".join(lines) + "\n")
    return {"mailbox_issues": mbx_issues, "dns_issues": dns_issues, "plan": plan, "skipped": skipped, "peak": peak, "triage": tri}


if __name__ == "__main__":
    r = run()
    print((OUT / "readiness-report.md").read_text())
