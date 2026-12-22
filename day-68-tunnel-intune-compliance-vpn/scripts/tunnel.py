"""TUNNEL - readiness checks before switching on 'require compliant device' and the VPN.

Commands:
  audit      check the Intune profiles export for gaps          -> out/profile-audit.md
  readiness  per device: VPN path + blockers                    -> out/readiness-report.md
  lockout    who would lose Microsoft 365 if CA101 were ON now  -> out/lockout-report.md
  plan       pilot -> wave 1 -> wave 2 with go/no-go checks     -> out/rollout-plan.md
  all        run everything

A teaching model of a few rules, not Intune's or Entra's engine. All data is fictional.
"""
import csv, json, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA, OUT, POL = ROOT / "data", ROOT / "out", ROOT / "policies"

MIN_OS = {"iOS": (17, 0), "iPadOS": (17, 0), "macOS": (14, 0), "Android": (12, 0)}
STALE_DAYS = 7
WAVES = ["GRP-PILOT", "GRP-WAVE1", "GRP-WAVE2"]


def read(name):
    with open(DATA / name, newline="") as f:
        return list(csv.DictReader(f))


def ver(text):
    parts = [p for p in text.replace(" ", ".").split(".") if p.isdigit()]
    return tuple(int(p) for p in (parts + ["0"])[:2])


def vpn_path(d):
    """Which remote-access path a device can use to reach the hosted servers."""
    p, e = d["platform"], d["enrolment"]
    if p in ("iOS", "iPadOS"):
        if e == "ADE-userless":
            return "none", "Userless/shared iPad: the Defender app (Tunnel client) isn't supported on userless devices - use a web app or a named account"
        if e == "UserEnrollment":
            return "Microsoft Tunnel (per-app only)", "User Enrollment supports per-app VPN only"
        return "Microsoft Tunnel", ""
    if p == "Android":
        if e == "Dedicated":
            return "none", "Android Enterprise dedicated devices aren't supported by Microsoft Tunnel"
        if ver(d["os_version"]) < (11, 0):
            return "none", "Android 10 lost Microsoft Tunnel support on 31 Mar 2026 - upgrade or replace"
        return "Microsoft Tunnel", ""
    if p in ("macOS", "Windows"):
        return "IKEv2 (Intune VPN profile + certificate)", "Microsoft Tunnel supports only iOS/iPadOS and Android"
    return "none", "Unknown platform"


def blockers(d):
    out = []
    if d["enrolled"] != "yes":
        out.append("not enrolled in Intune")
    if d["enrolled"] == "yes" and d["compliant"] != "yes":
        out.append("enrolled but not compliant")
    if d["last_checkin_days"] and int(d["last_checkin_days"]) > STALE_DAYS:
        out.append(f"no check-in for {d['last_checkin_days']} days")
    p = d["platform"]
    if p in MIN_OS and ver(d["os_version"]) < MIN_OS[p]:
        out.append(f"OS {d['os_version']} below minimum {MIN_OS[p][0]}")
    if p == "Windows" and d["os_version"].startswith("10"):
        out.append("Windows 10 is out of support - upgrade to Windows 11")
    return out


def audit():
    rows = read("intune-profiles.csv")
    bad = [r for r in rows if r["state"] != "ok"]
    lines = ["# Intune profile audit", "", f"{len(rows)} profiles checked, {len(bad)} need work before any enforcement.", ""]
    for r in bad:
        lines.append(f"- **{r['name']}** ({r['type']}, {r['platform']}): `{r['state']}` - {r['note'] or 'check it'}")
    (OUT / "profile-audit.md").write_text("\n".join(lines) + "\n")
    return bad


def readiness():
    devs = read("devices.csv")
    lines = ["# Device readiness", "", "| Device | User | Platform | VPN path | Blockers |", "|---|---|---|---|---|"]
    result = []
    for d in devs:
        path, note = vpn_path(d)
        bl = blockers(d)
        if path == "none":
            bl.append(note)
        result.append((d, path, bl))
        lines.append(f"| {d['device']} | {d['user']} | {d['platform']} {d['os_version']} | {path} | {'; '.join(bl) or 'ready'} |")
    ready = sum(1 for _, _, b in result if not b)
    lines += ["", f"**{ready} of {len(devs)} devices are ready.**"]
    (OUT / "readiness-report.md").write_text("\n".join(lines) + "\n")
    return result


def lockout():
    """Simulate CA101 ON: a user keeps access only with at least one ready, compliant device."""
    users = {u["user"]: u for u in read("users.csv")}
    ca = json.loads((POL / "CA101.json").read_text())
    excluded_groups = ca["conditions"]["users"]["excludeGroups"]
    assert "{{GRP-CA-BREAKGLASS}}" in excluded_groups, "CA101 must exclude break-glass accounts"
    per_user = {}
    for d, path, bl in readiness():
        per_user.setdefault(d["user"], []).append((d, bl))
    shared = {"office.tablet", "workshop.shared", "stores.scanner", "accounts.pc", "reception.pc"}
    lost, partial = [], []
    for user, items in sorted(per_user.items()):
        if users.get(user, {}).get("break_glass") == "yes" or user in shared:
            continue
        ok = [d for d, bl in items if not bl]
        if not ok:
            lost.append((user, items))
        elif len(ok) < len(items):
            partial.append((user, items))
    lines = ["# Lock-out simulation (CA101 = On)", "",
             "Break-glass accounts and shared/kiosk accounts are excluded (shared devices get CA103 instead).", "",
             f"## Would lose ALL Microsoft 365 access: {len(lost)}"]
    for user, items in lost:
        lines.append(f"- **{user}**: " + "; ".join(f"{d['device']} ({', '.join(bl)})" for d, bl in items))
    lines += ["", f"## Would lose access on SOME devices: {len(partial)}"]
    for user, items in partial:
        lines.append(f"- **{user}**: " + "; ".join(f"{d['device']} ({', '.join(bl)})" for d, bl in items if bl))
    (OUT / "lockout-report.md").write_text("\n".join(lines) + "\n")
    return lost, partial


def plan():
    res = readiness()
    lines = ["# Rollout plan", "",
             "Order: fix profiles -> compliance policies (report status only) -> VPN -> CA101 report-only -> CA101 On, group by group.", ""]
    for g in WAVES:
        members = [(d, bl) for d, _, bl in res if d["rollout_group"] == g]
        blocked = [d["device"] for d, bl in members if bl]
        go = "GO" if not blocked else f"NO-GO until fixed: {', '.join(blocked)}"
        lines.append(f"## {g} ({len(members)} devices) - {go}")
        lines += ["- Add the group to CA101 scope (report-only first, at least 3 working days).",
                  "- Check the sign-in logs' *Report-only* tab for 'failure' results for this group.",
                  "- Switch CA101 to On for this group; keep the rollback step below ready.", ""]
    lines += ["## Rollback", "Set CA101 back to report-only (one click, or `deploy.ps1 -ReportOnly CA101`). "
              "Break-glass accounts are excluded from every policy and tested before each wave."]
    (OUT / "rollout-plan.md").write_text("\n".join(lines) + "\n")
    return lines


def main(argv):
    OUT.mkdir(exist_ok=True)
    cmd = argv[1] if len(argv) > 1 else "all"
    if cmd in ("audit", "all"):
        print(f"audit: {len(audit())} profiles need work")
    if cmd in ("readiness", "all"):
        r = readiness()
        print(f"readiness: {sum(1 for _, _, b in r if not b)}/{len(r)} devices ready")
    if cmd in ("lockout", "all"):
        lost, partial = lockout()
        print(f"lockout: {len(lost)} users would lose everything, {len(partial)} would lose some devices")
    if cmd in ("plan", "all"):
        plan(); print("plan: out/rollout-plan.md")


if __name__ == "__main__":
    main(sys.argv)
