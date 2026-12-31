"""CROWN rules model: findings and a lock-out-safe order of steps for taking over a Microsoft 365 tenant.
Run from the day folder: python scripts/crown.py  (writes out/findings.md, out/target-roles.csv, out/takeover-plan.md)"""
import csv, pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
GA = "Global Administrator"
TARGET = [  # the end state: 2 break-glass + 1 named admin account = 3 Global Administrators (< 5)
    ("breakglass1@fabrikamllc.onmicrosoft.com", GA, "emergency only · passkey (FIDO2) · no licence"),
    ("breakglass2@fabrikamllc.onmicrosoft.com", GA, "emergency only · passkey (FIDO2) · no licence"),
    ("pat.admin@fabrikamllc.onmicrosoft.com", GA, "owner's separate admin account · MFA · no mailbox licence"),
    ("pat.admin@fabrikamllc.onmicrosoft.com", "Billing Administrator", "billing moves off the leaver"),
    ("chris.ng@fabrikam.example", "User Administrator", "unchanged: day-to-day user changes"),
]


def load(name):
    with open(ROOT / "data" / name) as f:
        return list(csv.DictReader(f))


def yes(v):
    return str(v).lower() == "true"


def findings(users, roles):
    u = {x["upn"]: x for x in users}
    out = []
    holders = [r for r in roles if r["role"] == GA]
    for r in roles:
        usr = u.get(r["upn"], {})
        if not yes(usr.get("current_employee", "True")) and usr.get("display_name", "").endswith("(left)"):
            out.append(("leaver-has-role", r["upn"], f"former employee still holds {r['role']}"))
        if r["role"] == GA and not yes(usr.get("mfa_registered", "False")):
            out.append(("admin-without-mfa", r["upn"], "Global Administrator with no MFA method registered"))
        if r["role"] == GA and "shared password" in usr.get("display_name", ""):
            out.append(("shared-admin", r["upn"], "nobody owns this account; the password may be known to others"))
        if r["role"] == GA and yes(usr.get("licensed", "False")):
            out.append(("licensed-admin", r["upn"], "admin account is also a daily, licensed mailbox account"))
    if not any(h["upn"].startswith("breakglass") for h in holders):
        out.append(("no-break-glass", "-", "no emergency access accounts"))
    if len({h["upn"] for h in holders}) >= 5:
        out.append(("too-many-ga", "-", "5 or more Global Administrators"))
    return out


def plan():
    """Steps in an order that never leaves the tenant with zero working Global Administrators."""
    return [
        "Get control: sign in with a working Global Administrator (if none works: call Microsoft support for tenant recovery, with DNS proof of the domain)",
        "Create breakglass1 + breakglass2 (cloud-only, *.onmicrosoft.com, no licence), register two FIDO2 passkeys each, test sign-in",
        "Create pat.admin (separate admin account), register MFA, assign Global Administrator + Billing Administrator, test sign-in",
        "Only now: remove Global Administrator and Billing Administrator from the leaver",
        "Reset the setup account's password and remove its role, or delete it once nothing depends on it",
        "Leaver: block sign-in, revoke sessions, convert mailbox to shared (delegate to the owner), then reclaim the licence",
        "Create the new business email account the owner asked for; update job titles and phone numbers",
        "Turn on sign-in alerts for the break-glass accounts; write down who holds the keys; diary a twice-yearly test",
    ]


def ga_count_never_zero(steps_effect):
    """steps_effect: list of +1/-1 changes to working Global Administrators, starting from 1."""
    n = 1
    for d in steps_effect:
        n += d
        if n < 1:
            return False
    return True


def main():
    users, roles = load("users.csv"), load("role-assignments.csv")
    (ROOT / "out").mkdir(exist_ok=True)
    f = findings(users, roles)
    (ROOT / "out/findings.md").write_text("# CROWN findings (fictional tenant)\n\n" + "\n".join(f"- **{k}** `{who}`: {why}" for k, who, why in f) + "\n")
    with open(ROOT / "out/target-roles.csv", "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(["upn", "role", "note"]); w.writerows(TARGET)
    (ROOT / "out/takeover-plan.md").write_text("# Takeover order (lock-out safe)\n\n" + "\n".join(f"{i}. {s}" for i, s in enumerate(plan(), 1)) + "\n")
    print(f"{len(f)} findings; target Global Administrators: {sum(r[1]==GA for r in TARGET)}")
    for k, who, why in f:
        print(f"- {k}: {who}")


if __name__ == "__main__":
    main()
