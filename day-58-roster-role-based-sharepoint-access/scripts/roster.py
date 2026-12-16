"""ROSTER – offline twin of the SharePoint access restructure (Day 58).

Commands
  audit      read data/current_permissions.csv + staff.csv, write out/audit-findings.csv and out/audit-summary.md
  plan       role matrix -> out/group_membership.csv, out/access-diff.csv, out/change-waves.csv
  jml        process data/hr_changes.csv -> out/jml-actions.csv (joiners, movers, leavers)
  provision  write out/provision.ps1 (Microsoft Graph + PnP PowerShell sample, untested)
  all        run everything

Standard library only. All data is fictional (fabrikam-health.example).
"""
import csv, collections, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA, OUT = ROOT / "data", ROOT / "out"
LEVELS = {"": 0, "Read": 1, "View": 1, "Edit": 2, "Full Control": 3}

# Where today's content will live after the restructure (longest prefix wins).
SITE_MAP = [
    ("Shared/Shared Documents/Intake", "Intake"),
    ("Shared/Shared Documents/Billing", "Billing"),
    ("Shared/Shared Documents/Clinical", "ClinicalOps"),
    ("Shared/Shared Documents/HR", "HR"),
    ("Shared/Shared Documents", "Home"),
    ("Operations/Lists/Intake Tracker", "Intake"),
    ("Operations/Lists/Billing Follow-ups", "Billing"),
    ("Operations/Lists/Staff Onboarding", "HR"),
    ("Operations/", "Intake"),  # the Intake Tracker inherits from the Operations site root
    ("Management/", "Management"),
]


def read(name):
    with open(DATA / name, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def write(name, header, rows):
    OUT.mkdir(exist_ok=True)
    with open(OUT / name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


def target_site(site, path):
    key = f"{site}{path}" if path.startswith("/") else f"{site}/{path}"
    for prefix, target in SITE_MAP:
        if key.startswith(prefix):
            return target
    return "Unmapped"


def sensitivity():
    return {r["site"]: r["sensitivity"] for r in read("target_sites.csv")}


# ---------------------------------------------------------------- audit
def audit():
    staff = {r["upn"]: r for r in read("staff.csv")}
    sens = sensitivity()
    findings = []
    for i, r in enumerate(read("current_permissions.csv"), 1):
        tgt = target_site(r["site"], r["path"])
        phi = "PHI" in sens.get(tgt, "") or "Highly" in sens.get(tgt, "")
        loc = f'{r["site"]}{r["path"]}'
        p, t = r["principal"], r["principal_type"]
        if t == "EEEU":
            findings.append(("F01", "High", loc, p, "Everyone except external users has " + r["level"], tgt))
        if r["link_scope"] == "Anyone":
            findings.append(("F02", "High", loc, p, "Anyone link (no sign-in) on " + r["level"], tgt))
        if r["link_scope"] == "Organization" and phi:
            findings.append(("F03", "High", loc, p, "Organization-wide link on sensitive content", tgt))
        if t == "User" and staff.get(p, {}).get("status") == "Leaver":
            findings.append(("F05", "High", loc, p, "Leaver still has " + r["level"], tgt))
        elif t == "User" and r["granted_via"] == "Direct":
            findings.append(("F04", "Medium", loc, p, "Direct user grant instead of a role group", tgt))
        if t == "Guest":
            findings.append(("F06", "High" if phi else "Medium", loc, p, "External guest on " + ("PHI" if phi else "content"), tgt))
        if r["level"] == "Full Control" and t == "User" and staff.get(p, {}).get("department") not in ("IT",):
            findings.append(("F07", "Medium", loc, p, "Full Control given to a person, not an owners group", tgt))
        if r["granted_via"] in ("Direct", "SharingLink") and r["path"] not in ("/",):
            findings.append(("F08", "Low", loc, p, "Unique permissions below site level (broken inheritance)", tgt))
    for sp in read("current_sp_groups.csv"):
        if staff.get(sp["member"], {}).get("status") == "Leaver":
            findings.append(("F05", "High", f'{sp["site"]} ({sp["sp_group"]})', sp["member"], "Leaver still in a SharePoint group", target_site(sp["site"], "/")))
    write("audit-findings.csv", ["rule", "severity", "location", "principal", "finding", "target_site"], findings)

    by_rule = collections.Counter(f[0] for f in findings)
    by_sev = collections.Counter(f[1] for f in findings)
    names = {"F01": "Everyone except external users", "F02": "Anyone links", "F03": "Org-wide links on sensitive content",
             "F04": "Direct user grants", "F05": "Leavers with access", "F06": "External guests",
             "F07": "Full Control to individuals", "F08": "Broken inheritance"}
    lines = ["# ROSTER audit summary (fictional tenant)", "",
             f"Permission entries read: {len(read('current_permissions.csv'))}  ",
             f"Findings: {len(findings)} (High {by_sev['High']}, Medium {by_sev['Medium']}, Low {by_sev['Low']})", "",
             "| Rule | What | Count |", "|---|---|---|"]
    lines += [f"| {k} | {names[k]} | {by_rule[k]} |" for k in sorted(by_rule)]
    lines += ["", "Fix order: F02/F01/F05 first (wave 1, no content moves), then move content into role-based sites, "
              "then remove direct grants and old links (wave 3)."]
    (OUT / "audit-summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return findings


# ---------------------------------------------------------------- plan
def memberships(staff_rows):
    roles = read("role_matrix.csv")
    out = []
    for s in staff_rows:
        if s.get("status", "Active") != "Active":
            continue
        for r in roles:
            dept_ok = r["department"] in ("*", s["department"])
            title_ok = r["job_titles"] == "*" or s["job_title"] in r["job_titles"].split("|")
            if dept_ok and title_ok:
                out.append((r["entra_group"], s["upn"], r["role"]))
    return out


def access_after(members):
    grants = collections.defaultdict(list)
    for g in read("target_access.csv"):
        grants[g["entra_group"]].append((g["site"], g["level"]))
    acc = collections.defaultdict(dict)
    for group, upn, _ in members:
        for site, lvl in grants[group]:
            if LEVELS[lvl] > LEVELS[acc[upn].get(site, "")]:
                acc[upn][site] = lvl
    return acc


def access_before(staff_upns):
    acc = collections.defaultdict(dict)

    def give(upn, site, lvl):
        if LEVELS[lvl] > LEVELS[acc[upn].get(site, "")]:
            acc[upn][site] = lvl

    sp = collections.defaultdict(list)
    for m in read("current_sp_groups.csv"):
        sp[(m["site"], m["sp_group"])].append(m["member"])
    for r in read("current_permissions.csv"):
        tgt = target_site(r["site"], r["path"])
        lvl = "Read" if r["level"] == "View" else r["level"]
        if r["principal_type"] == "User":
            give(r["principal"], tgt, lvl)
        elif r["principal_type"] == "SharePointGroup":
            for u in sp[(r["site"], r["principal"])]:
                give(u, tgt, lvl)
        elif r["principal_type"] == "EEEU" or r["link_scope"] == "Organization":
            for u in staff_upns:
                give(u, tgt, lvl)
    return acc


def plan():
    staff = read("staff.csv")
    members = memberships(staff)
    write("group_membership.csv", ["entra_group", "member", "because_role"], sorted(members))
    after = access_after(members)
    before = access_before([s["upn"] for s in staff])
    diff = []
    for s in staff:
        u = s["upn"]
        for site in sorted(set(before[u]) | set(after[u])):
            b, a = before[u].get(site, ""), after[u].get(site, "")
            change = "Same" if b == a else "Gained" if not b else "Removed" if not a else (
                "Raised" if LEVELS[a] > LEVELS[b] else "Lowered")
            diff.append((u, s["status"], site, b or "-", a or "-", change))
    write("access-diff.csv", ["user", "status", "site", "before", "after", "change"], diff)

    # change waves for owner approval
    waves, n = [], 0

    def add(wave, action, target, detail, approver):
        nonlocal n
        n += 1
        waves.append((f"C{n:03d}", wave, action, target, detail, approver))

    for g in sorted({m[0] for m in members}):
        add(0, "Create Entra security group", g, f"{sum(1 for m in members if m[0] == g)} members from role matrix", "IT")
    for site in read("target_sites.csv"):
        add(0, "Create site", site["site"], f'{site["purpose"]} · label: {site["sensitivity"]}', "Operations Director")
    for f in audit():
        if f[0] in ("F01", "F02", "F05"):
            add(1, "Remove access now", f[2], f"{f[3]}: {f[4]}", "Operations Director")
    for d in read("dependencies.csv"):
        add(2, "Move + repoint", d["item"], f'{d["current_location"]} -> {d["target_location"]}: {d["action"]}', d["owner"])
    for g in read("target_access.csv"):
        add(2, "Grant group", g["site"], f'{g["entra_group"]} = {g["level"]}', "Site owner")
    for f in audit():
        if f[0] in ("F03", "F04", "F06", "F07"):
            add(3, "Remove after move", f[2], f"{f[3]}: {f[4]}", "Site owner")
    for site in read("target_sites.csv"):
        if site["rac_group"]:
            add(3, "Restricted access control", site["site"], f'Only {site["rac_group"]} (needs SharePoint Advanced Management)', "IT")
    add(4, "Site access review", "All PHI sites", "Owners confirm members every quarter", "Site owners")
    write("change-waves.csv", ["id", "wave", "action", "target", "detail", "approver"], waves)
    return members, diff, waves


# ---------------------------------------------------------------- joiner / mover / leaver
def jml():
    roles_by_user = {}
    staff = {s["upn"]: s for s in read("staff.csv")}
    rows = []
    for c in read("hr_changes.csv"):
        old = staff.get(c["upn"])
        old_groups = {m[0] for m in memberships([old])} if old and old["status"] == "Active" else set()
        if c["event"] == "Leaver":
            new_groups = set()
        else:
            new_groups = {m[0] for m in memberships([{**c, "status": "Active"}])}
        for g in sorted(new_groups - old_groups):
            rows.append((c["effective_date"], c["upn"], c["event"], "Add to group", g))
        for g in sorted(old_groups - new_groups):
            rows.append((c["effective_date"], c["upn"], c["event"], "Remove from group", g))
        if c["event"] == "Leaver":
            for step in ("Block sign-in and revoke sessions", "Remove sharing links the person created",
                         "Transfer OneDrive to manager", "Remove from any SharePoint groups (audit F05)"):
                rows.append((c["effective_date"], c["upn"], c["event"], step, "-"))
        roles_by_user[c["upn"]] = new_groups
    write("jml-actions.csv", ["effective_date", "upn", "event", "action", "group"], rows)
    return rows


# ---------------------------------------------------------------- provisioning script
def provision():
    groups = sorted({r["entra_group"] for r in read("role_matrix.csv")})
    L = ["# ROSTER provisioning sample – generated by scripts/roster.py. UNTESTED: run in a trial tenant first.",
         "# Needs: Microsoft.Graph PowerShell (Group.ReadWrite.All), PnP.PowerShell (your own app registration),",
         "#        SharePoint Online Management Shell for Restricted access control (SharePoint Advanced Management).",
         '$tenant = "fabrikamhealth"   # fictional', "",
         "Connect-MgGraph -Scopes Group.ReadWrite.All", "$ids = @{}"]
    for g in groups:
        L.append(f'$ids["{g}"] = (New-MgGroup -DisplayName "{g}" -MailEnabled:$false -MailNickname "{g.lower()}" -SecurityEnabled).Id')
    L += ["", "# Sites (communication / team sites without a Microsoft 365 group; owners come from the role groups)"]
    for s in read("target_sites.csv"):
        L.append(f'New-PnPSite -Type TeamSiteWithoutMicrosoft365Group -Title "{s["site"]}" '
                 f'-Url "https://$tenant.sharepoint.com/sites/{s["site"].lower()}"')
    L += ["", "# Grants: Entra security groups are added by claim, never individual people"]
    for g in read("target_access.csv"):
        L.append(f'Connect-PnPOnline -Url "https://$tenant.sharepoint.com/sites/{g["site"].lower()}" -Interactive -ClientId $env:PNP_CLIENT_ID')
        L.append(f'Set-PnPWebPermission -User "c:0t.c|tenant|$($ids["{g["entra_group"]}"])" -AddRole "{g["level"]}"')
    L += ["", "# Restricted access control on PHI / HR sites (check the cmdlet parameters in the current docs)",
          f'Connect-SPOService -Url "https://$tenant-admin.sharepoint.com"']
    for s in read("target_sites.csv"):
        if s["rac_group"]:
            L.append(f'Set-SPOSite -Identity "https://$tenant.sharepoint.com/sites/{s["site"].lower()}" '
                     f'-RestrictedAccessControl $true -AddRestrictedAccessControlGroups $ids["{s["rac_group"]}"]')
    (OUT / "provision.ps1").write_text("\n".join(L) + "\n", encoding="utf-8")
    return L


def main(argv):
    cmd = argv[1] if len(argv) > 1 else "all"
    if cmd in ("audit", "all"):
        f = audit()
        print(f"audit: {len(f)} findings -> out/audit-findings.csv, out/audit-summary.md")
    if cmd in ("plan", "all"):
        m, d, w = plan()
        lost = sum(1 for r in d if r[5] in ("Removed", "Lowered") and r[1] == "Active")
        print(f"plan: {len(m)} memberships, {len(d)} access rows ({lost} reductions for active staff to approve), {len(w)} changes")
    if cmd in ("jml", "all"):
        print(f"jml: {len(jml())} actions -> out/jml-actions.csv")
    if cmd in ("provision", "all"):
        print(f"provision: {len(provision())} lines -> out/provision.ps1")


if __name__ == "__main__":
    main(sys.argv)
