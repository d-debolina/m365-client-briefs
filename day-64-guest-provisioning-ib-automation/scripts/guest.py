"""GUEST – Governed, Unattended, Entra-invited, Segmented, Tested.

Offline twin of the two Azure Automation runbooks in ../runbooks. It runs the same decisions against sample data,
so you can test every rule (and show a client the audit trail) without a tenant:

  Runbook 1  Guest provisioning: validate -> de-duplicate -> allow-list -> invite -> GAL visibility -> status back
  Runbook 2  IB alignment: new Teams from a groups delta -> authorised? -> Implicit to Open (site AND group)
             -> guest People Picker suggestions -> sharing check against the tenant

Nothing is changed anywhere: every action is a planned row. Standard library only.
Run from the day folder:  python scripts/guest.py
"""
import csv, json, re, hashlib, pathlib, datetime as dt

ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA, OUT = ROOT / "data", ROOT / "out"
EMAIL = re.compile(r"^[^@\s]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")
SHARING_ORDER = ["Disabled", "ExistingExternalUserSharingOnly", "ExternalUserSharingOnly", "ExternalUserAndGuestSharing"]
RUN_ID = "run-" + dt.datetime(2026, 12, 19, 6, 0).strftime("%Y%m%dT%H%M")


def read_csv(name):
    with open(DATA / name, newline="") as f:
        return list(csv.DictReader(f))


def key(*parts):
    """Idempotency key: same request + same guest = same key, so a rerun never invites twice."""
    return hashlib.sha256("|".join(p.strip().lower() for p in parts).encode()).hexdigest()[:16]


# --------------------------------------------------------------------------- runbook 1
def plan_guests(requests, rules, allow, users):
    rule_of = {r["Domain"].lower(): r["Rule"] for r in rules}
    known = {}
    for u in users:
        for m in [u.get("mail") or "", u.get("userPrincipalName") or ""] + u.get("otherMails", []):
            known[m.lower()] = u
    allow_domains = {d.lower() for d in allow["domains"]}
    seen, plan, allow_adds = set(), [], []
    for r in requests:
        if r["Status"] != "Pending":
            continue
        email = r["GuestEmail"].strip().lower()
        row = {"RequestID": r["RequestID"], "GuestEmail": email, "ProcessingKey": key(r["RequestID"], email),
               "Action": "", "GAL": "", "NewStatus": "", "Message": ""}
        domain = email.split("@")[-1] if "@" in email else ""
        if not EMAIL.match(email):
            row.update(Action="reject", NewStatus="Rejected", Message="Not a valid email address")
        elif not r["Sponsor"].strip():
            row.update(Action="hold", NewStatus="Needs info", Message="No sponsor – every guest needs an internal owner")
        elif email in seen:
            row.update(Action="skip", NewStatus="Duplicate", Message="Same guest requested earlier in this run")
        elif rule_of.get(domain) == "Restricted":
            row.update(Action="reject", NewStatus="Rejected", Message=f"Domain {domain} is restricted")
        elif rule_of.get(domain) != "Approved":
            row.update(Action="hold", NewStatus="Needs domain approval", Message=f"Domain {domain} isn't in Domain Rules")
        else:
            seen.add(email)
            gal = "show" if r["ShowInGAL"] == "Yes" else "hide"
            if domain not in allow_domains and domain not in allow_adds:
                allow_adds.append(domain)
            if email in known:
                row.update(Action="existing", GAL=gal, NewStatus="Completed",
                           Message=f"Already in directory ({known[email]['userType']}) – no invitation, GAL set")
            else:
                row.update(Action="invite", GAL=gal, NewStatus="Completed",
                           Message="Invitation created (no email; sponsor sends the redeem link)")
        plan.append(row)
    return plan, allow_adds


# --------------------------------------------------------------------------- runbook 2
def plan_sites(delta, state, auths):
    tenant_level = SHARING_ORDER.index(state["tenant"]["SharingCapability"])
    auth = {a["MailNickname"]: a for a in auths}
    plan = []
    for g in delta["value"]:
        if "@removed" in g:
            plan.append({"Group": g["displayName"], "Action": "ignore", "Changes": "", "Message": "Group deleted"})
            continue
        if "Team" not in g.get("resourceProvisioningOptions", []):
            plan.append({"Group": g["displayName"], "Action": "ignore", "Changes": "", "Message": "Not a team"})
            continue
        site = state["sites"].get(g["id"])
        a = auth.get(g["mailNickname"])
        if not site:
            plan.append({"Group": g["displayName"], "Action": "retry", "Changes": "", "Message": "Site not provisioned yet – next run"})
            continue
        if not a or a["Authorised"] != "Yes":
            plan.append({"Group": g["displayName"], "Action": "leave", "Changes": "",
                         "Message": f"Not authorised – stays {site['InformationBarriersMode']}"})
            continue
        if site["InformationBarriersMode"] not in ("Implicit", "Open"):
            plan.append({"Group": g["displayName"], "Action": "exception", "Changes": "",
                         "Message": f"Mode is {site['InformationBarriersMode']} – a person decides, the job never overrides it"})
            continue
        changes, notes = [], []
        if site["InformationBarriersMode"] == "Implicit":
            changes.append("site IB Implicit->Open")
        if site["GroupIBMode"] != "Open":
            changes.append(f"group IB {site['GroupIBMode']}->Open")
        if not site["ShowPeoplePickerSuggestionsForGuestUsers"]:
            changes.append("guest People Picker on")
        target = a["TargetSharing"]
        if SHARING_ORDER.index(target) > tenant_level:
            target = state["tenant"]["SharingCapability"]
            notes.append(f"requested {a['TargetSharing']} is wider than the tenant – capped at {target}")
        if site["SharingCapability"] != target:
            changes.append(f"sharing {site['SharingCapability']}->{target}")
        action = "change" if changes else "no-op"
        plan.append({"Group": g["displayName"], "Action": action, "Changes": "; ".join(changes),
                     "Message": "; ".join(notes) or ("Already aligned" if not changes else "")})
    return plan


# --------------------------------------------------------------------------- report
def main():
    OUT.mkdir(exist_ok=True)
    reqs, rules = read_csv("guest_requests.csv"), read_csv("domain_rules.csv")
    allow = json.loads((DATA / "entra_allow_list.json").read_text())
    users = json.loads((DATA / "existing_users.json").read_text())
    delta = json.loads((DATA / "groups_delta.json").read_text())
    state = json.loads((DATA / "site_state.json").read_text())
    auths = read_csv("site_authorisations.csv")

    gplan, allow_adds = plan_guests(reqs, rules, allow, users)
    splan = plan_sites(delta, state, auths)
    warnings = []
    if not state["tenant"].get("AppBypassInformationBarriers"):
        warnings.append("AppBypassInformationBarriers is off – an app-only runbook can't reach IB-protected sites")

    for name, rows in [("guest-plan.csv", gplan), ("ib-plan.csv", splan)]:
        with open(OUT / name, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
    with open(OUT / "audit-log.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["RunId", "Runbook", "Target", "Action", "Detail"])
        for r in gplan:
            w.writerow([RUN_ID, "GuestProvisioning", r["GuestEmail"], r["Action"], r["Message"]])
        for d in allow_adds:
            w.writerow([RUN_ID, "GuestProvisioning", d, "allow-list add", "Approved in Domain Rules, missing from Entra allow list"])
        for r in splan:
            w.writerow([RUN_ID, "IBAlignment", r["Group"], r["Action"], r["Changes"] or r["Message"]])

    count = lambda rows, a: sum(r["Action"] == a for r in rows)
    md = [f"# GUEST dry run – {RUN_ID} (fictional tenant)", "",
          "## Runbook 1 – guest provisioning",
          f"- {len(gplan)} pending requests: {count(gplan, 'invite')} invite, {count(gplan, 'existing')} already exist, "
          f"{count(gplan, 'reject')} rejected, {count(gplan, 'hold')} on hold, {count(gplan, 'skip')} duplicate",
          f"- Allow-list additions: {', '.join(allow_adds) or 'none'}", ""]
    md += [f"- `{r['RequestID']}` {r['GuestEmail']} → **{r['Action']}** {('(GAL ' + r['GAL'] + ')') if r['GAL'] else ''} – {r['Message']}" for r in gplan]
    md += ["", "## Runbook 2 – Information Barriers alignment",
           f"- {len(splan)} groups in the delta: {count(splan, 'change')} to change, {count(splan, 'no-op')} already aligned, "
           f"{count(splan, 'exception')} exceptions, {count(splan, 'leave')} not authorised, {count(splan, 'ignore')} ignored", ""]
    md += [f"- {r['Group']} → **{r['Action']}** {r['Changes']} {('– ' + r['Message']) if r['Message'] else ''}" for r in splan]
    md += ["", "## Warnings"] + ([f"- {w}" for w in warnings] or ["- none"])
    md += ["", f"Next delta link saved: `{delta['@odata.deltaLink']}`"]
    (OUT / "run-report.md").write_text("\n".join(md) + "\n")

    print(f"Guests: {count(gplan, 'invite')} invite, {count(gplan, 'existing')} existing, {count(gplan, 'reject')} rejected, "
          f"{count(gplan, 'hold')} hold, {count(gplan, 'skip')} duplicate; allow-list adds: {allow_adds}")
    print(f"Sites: {count(splan, 'change')} change, {count(splan, 'no-op')} no-op, {count(splan, 'exception')} exception, "
          f"{count(splan, 'leave')} leave, {count(splan, 'ignore')} ignore")
    print("Report: out/run-report.md")
    return gplan, allow_adds, splan, warnings


if __name__ == "__main__":
    main()
