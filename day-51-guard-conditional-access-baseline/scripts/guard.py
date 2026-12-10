"""GUARD – Grant, Users, Apps, Report-only, Devices.

A small offline kit for a Conditional Access baseline kept as code:
  lint      check every policy file against the baseline rules (break-glass excluded, naming, state, ...)
  simulate  replay sample sign-ins against the policies and write an impact report (who would break?)
  plan      write a staged rollout plan from the lint + simulation results

This is a teaching model. The real evaluation is done by Microsoft Entra (report-only mode, the
What If tool / Test-MgIdentityConditionalAccess). It covers only the conditions used in policies/.
"""
import argparse, csv, json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
BREAK_GLASS = "group:GRP-CA-Exclude-BreakGlass"
NAME_RE = re.compile(r"^CA\d{3}-[A-Za-z]+-[A-Za-z]+-[A-Za-z]+")
STATES = {"enabled", "disabled", "enabledForReportingButNotEnforced"}
# Built-in authentication strengths and the methods that satisfy them (simplified)
STRENGTH = {
    "00000000-0000-0000-0000-000000000002": ("MFA", {"sms", "authenticator", "fido2", "whfb"}),
    "00000000-0000-0000-0000-000000000003": ("Passwordless MFA", {"authenticator_passwordless", "fido2", "whfb"}),
    "00000000-0000-0000-0000-000000000004": ("Phishing-resistant MFA", {"fido2", "whfb"}),
}


def load(root=ROOT, policy_dir="policies"):
    policies = [json.loads(p.read_text()) for p in sorted((root / policy_dir).glob("*.json"))]
    roles = json.loads((root / "data" / "admin-roles.json").read_text())
    with open(root / "data" / "personas.csv", newline="") as f:
        people = {r["upn"]: r for r in csv.DictReader(f)}
    with open(root / "data" / "signins.csv", newline="") as f:
        signins = list(csv.DictReader(f))
    return policies, roles, people, signins


# ---------------------------------------------------------------- lint
def lint(policies):
    issues = []  # (level, policy, message)
    for p in policies:
        name, c = p["displayName"], p["conditions"]
        u, g = c.get("users", {}), p.get("grantControls", {})
        if not NAME_RE.match(name):
            issues.append(("BLOCK", name, "name doesn't follow CA<nnn>-<Persona>-<Type>-<Apps>-... standard"))
        if p.get("state") not in STATES:
            issues.append(("BLOCK", name, f"unknown state {p.get('state')}"))
        if BREAK_GLASS not in u.get("excludeGroups", []):
            issues.append(("BLOCK", name, "break-glass group is not excluded"))
        if p.get("state") == "enabled":
            issues.append(("WARN", name, "policy is 'enabled' without a report-only history in this repo"))
        if u.get("excludeUsers"):
            issues.append(("WARN", name, f"individual users excluded ({', '.join(u['excludeUsers'])}): use a reviewed group"))
        if "mfa" in g.get("builtInControls", []):
            issues.append(("INFO", name, "uses 'Require MFA'; consider an authentication strength instead"))
        if c.get("clientAppTypes") not in (None, ["all"]) and "block" not in g.get("builtInControls", []):
            issues.append(("WARN", name, f"only covers {c['clientAppTypes']}: legacy clients slip through"))
        if "includeUserActions" in c.get("applications", {}) and p.get("state") == "enabledForReportingButNotEnforced":
            issues.append(("WARN", name, "user actions aren't evaluated in report-only: pilot with a group instead"))
        if "block" in g.get("builtInControls", []) and u.get("includeUsers") == ["All"] and len(u.get("excludeGroups", [])) > 2:
            issues.append(("INFO", name, f"block for all users with {len(u['excludeGroups'])} exclusion groups: review them"))
        for ex in u.get("excludeGroups", []):
            if ex.endswith("-Temp"):
                issues.append(("INFO", name, f"temporary exclusion {ex}: must be empty before go-live"))
        if p.get("_guardNote"):
            issues.append(("INFO", name, p["_guardNote"]))
    return issues


# ---------------------------------------------------------------- simulate
def _in_scope(p, person, roles):
    u = p["conditions"].get("users", {})
    groups = {f"group:{g}" for g in person["groups"].split(";") if g}
    if groups & set(u.get("excludeGroups", [])):
        return False
    role_ids = {roles[r] for r in person["roles"].split(";") if r}
    if "includeGuestsOrExternalUsers" in u:
        return person["user_type"] == "guest"
    if u.get("includeUsers") == ["All"]:
        return True
    return bool(role_ids & set(u.get("includeRoles", [])))


def _applies(p, person, s, roles):
    c = p["conditions"]
    if not _in_scope(p, person, roles):
        return False
    apps = c.get("applications", {})
    if "includeUserActions" in apps:
        return s["action"] == "registersecurityinfo"
    if s["action"] != "signin":
        return False
    cats = c.get("clientAppTypes", ["all"])
    if cats != ["all"] and s["client_app"] not in cats:
        return False
    flows = c.get("authenticationFlows", {}).get("transferMethods")
    if flows and s["auth_flow"] not in flows.split(","):
        return False
    risk = c.get("signInRiskLevels")
    if risk and s["signin_risk"] not in risk:
        return False
    return True


def evaluate(p, person, s, roles):
    """Return None (not applied) or an outcome string."""
    if not _applies(p, person, s, roles):
        return None
    g = p.get("grantControls", {})
    if "block" in g.get("builtInControls", []):
        return "BLOCK"
    sid = g.get("authenticationStrength", {}).get("id")
    if sid:
        label, ok = STRENGTH[sid]
        method = person["strongest_method"]
        if method in ok:
            return "PASS"
        if method == "none":
            return f"NEEDS {label} (no method registered)"
        return f"NEEDS {label} (has only {method})"
    return "PASS"


def simulate(policies, roles, people, signins):
    rows = []
    for s in signins:
        person = people[s["upn"]]
        for p in policies:
            out = evaluate(p, person, s, roles)
            if out:
                rows.append({"signin": s["id"], "upn": s["upn"], "app": s["app"], "policy": p["displayName"][:5],
                             "state": p["state"], "outcome": out})
    return rows


def impact_md(rows, signins, policies):
    lines = ["# GUARD impact report (simulated)", "",
             "Sample sign-ins replayed against the policies in `policies/`. Report-only and disabled policies are",
             "evaluated as if they were on, so you can see who would break *before* anyone does.", "",
             "## Per policy", "", "| Policy | State | Applies to | Would block | Would need a stronger method |",
             "|---|---|---|---|---|"]
    for p in policies:
        pid = p["displayName"][:5]
        mine = [r for r in rows if r["policy"] == pid]
        lines.append(f"| {p['displayName']} | {p['state']} | {len(mine)} | "
                     f"{sum(r['outcome'] == 'BLOCK' for r in mine)} | {sum(r['outcome'].startswith('NEEDS') for r in mine)} |")
    lines += ["", "## Sign-ins that would break", "", "| Sign-in | User | App | Policy | Outcome |", "|---|---|---|---|---|"]
    for r in rows:
        if r["outcome"] != "PASS":
            lines.append(f"| {r['signin']} | {r['upn']} | {r['app']} | {r['policy']} | {r['outcome']} |")
    untouched = [s["id"] for s in signins if not any(r["signin"] == s["id"] for r in rows)]
    lines += ["", f"Sign-ins no policy applies to: {', '.join(untouched) or 'none'} "
              "(expected only for break-glass and excluded service accounts).", ""]
    return "\n".join(lines)


# ---------------------------------------------------------------- plan
def plan_md(issues, rows):
    breaking = sorted({(r["upn"], r["outcome"]) for r in rows if r["outcome"] != "PASS"})
    blocks = [i for i in issues if i[0] == "BLOCK"]
    lines = ["# GUARD rollout plan", "",
             "## Wave 0: before any policy (day 1)",
             "- Two cloud-only emergency access accounts with FIDO2 keys in GRP-CA-Exclude-BreakGlass; sign-in alert.",
             "- Export existing policies (`deploy.ps1 -BackupOnly`).",
             "- Check the Microsoft-managed and Baseline security mode policies already in the tenant.",
             f"- Lint must be clean: {len(blocks)} BLOCK issue(s) right now.", "",
             "## Wave 1: report-only (at least 1 week)",
             "- Deploy CA000, CA001, CA002, CA003, CA005 as report-only. Review the Report-only tab in sign-in logs.",
             "- Fix the people below before switching anything on:", ""]
    lines += [f"  - {u}: {o}" for u, o in breaking] or ["  - nobody"]
    lines += ["", "## Wave 2: switch on, smallest blast radius first",
              "1. CA002 admins (after every admin has a FIDO2 key or Windows Hello)",
              "2. CA000 legacy auth (after the copier uses a supported method and the temp group is empty)",
              "3. CA003 device code flow (Teams Rooms excluded via their group)",
              "4. CA001 all users + CA005 guests (after an MFA registration campaign)",
              "5. CA004 security info registration: pilot group first, because user actions can't run in report-only", "",
              "## Rollback", "- Set the policy back to report-only; never delete. Deleted policies can be restored for 30 days.", ""]
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("cmd", choices=["lint", "simulate", "plan"])
    ap.add_argument("--dir", default="policies", help="policy folder (e.g. data/existing-policies)")
    a = ap.parse_args(argv)
    policies, roles, people, signins = load(policy_dir=a.dir)
    issues = lint(policies)
    if a.cmd == "lint":
        for lvl, name, msg in issues:
            print(f"{lvl:5} {name[:28]:28}  {msg}")
        print(f"\n{sum(i[0] == 'BLOCK' for i in issues)} BLOCK, {sum(i[0] == 'WARN' for i in issues)} WARN, "
              f"{sum(i[0] == 'INFO' for i in issues)} INFO")
        return 1 if any(i[0] == "BLOCK" for i in issues) else 0
    rows = simulate(policies, roles, people, signins)
    out = ROOT / "out"
    out.mkdir(exist_ok=True)
    if a.cmd == "simulate":
        (out / "impact-report.md").write_text(impact_md(rows, signins, policies))
        bad = [r for r in rows if r["outcome"] != "PASS"]
        for r in bad:
            print(f"{r['signin']}  {r['policy']}  {r['upn']:38} {r['outcome']}")
        print(f"\n{len(bad)} sign-in/policy pairs would break -> out/impact-report.md")
    else:
        (out / "rollout-plan.md").write_text(plan_md(issues, rows))
        print("-> out/rollout-plan.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
