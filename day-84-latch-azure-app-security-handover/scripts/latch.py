"""LATCH rules model: Key Vault access policies -> Azure RBAC plan, app-settings secret scan, rotation plan.
Run from the day folder: python scripts/latch.py   (writes out/rbac-plan.csv, out/rotation-plan.csv, out/findings.md)"""
import csv, json, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parents[1]
KV_REF = re.compile(r"^@Microsoft\.KeyVault\((?P<body>.+)\)$")
SECRETISH = re.compile(r"(password|secret|key|connectionstring|pwd)", re.I)


def role_for(policy):
    """Least-privilege built-in Key Vault data-plane role for one access policy, or None if it should go."""
    if not policy.get("still_needed", True):
        return None
    s, k, c = (set(policy.get(x, [])) for x in ("secrets", "keys", "certificates"))
    if "all" in s | k | c or (k and c):
        return "Key Vault Administrator"
    if k:
        return "Key Vault Crypto User"
    if c:
        return "Key Vault Certificate User"
    if s & {"set", "delete", "purge", "recover", "backup", "restore"}:
        return "Key Vault Secrets Officer"
    if s:
        return "Key Vault Secrets User"
    return None


def rbac_plan(vault):
    rows = []
    for p in vault["accessPolicies"]:
        r = role_for(p)
        rows.append({"principal": p["principal"], "type": p["type"],
                     "action": "assign" if r else "do not migrate (remove)", "role": r or "",
                     "scope": f"vault {vault['vault']}"})
    return rows


def scan_settings(settings):
    """Findings for inline secrets, pinned Key Vault versions and SMTP Basic auth."""
    out = []
    for name, value in settings.items():
        m = KV_REF.match(value)
        if m:
            if "SecretVersion=" in m.group("body"):
                out.append(("pinned-version", name, "Key Vault reference pins a version, so rotation won't reach the app"))
            continue
        if "Password=" in value or (SECRETISH.search(name) and value):
            out.append(("inline-secret", name, "secret stored as a plain app setting"))
    if "Smtp__Password" in settings and settings.get("Smtp__Host", "").endswith("office365.com"):
        out.append(("smtp-basic-auth", "Smtp__*", "SMTP AUTH with a password: move to Microsoft Graph sendMail with an app identity"))
    return out


def rotation_plan(secrets, leaver_could_read_all=True):
    """Order: inline secrets first (they leave with the app setting export), then anything a leaver could read."""
    plan = []
    for s in secrets:
        if s["name"] == "SmtpPassword":
            how = "retire: replaced by Graph + managed identity, then reset the mailbox password"
        elif s["name"] == "DbPassword":
            how = "prefer Entra auth for Azure SQL with the app's managed identity; else rotate login, store as Key Vault reference"
        elif s["name"] == "GitHubDeploySecret":
            how = "retire: GitHub Actions OIDC federated credential, then delete the client secret"
        else:
            how = "new version in Key Vault (versionless reference), then revoke the old value at the source"
        prio = 1 if s["stored_in"].startswith("inline") else 2 if leaver_could_read_all else 3
        plan.append({"name": s["name"], "priority": prio, "how": how, "test_first": "yes"})
    return sorted(plan, key=lambda r: (r["priority"], r["name"]))


def main():
    vault = json.loads((ROOT / "data/keyvault-access-policies.json").read_text())
    settings = json.loads((ROOT / "data/app-settings.json").read_text())
    with open(ROOT / "data/secrets-inventory.csv") as f:
        secrets = list(csv.DictReader(f))
    (ROOT / "out").mkdir(exist_ok=True)
    rb = rbac_plan(vault)
    with open(ROOT / "out/rbac-plan.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rb[0])); w.writeheader(); w.writerows(rb)
    rot = rotation_plan(secrets)
    with open(ROOT / "out/rotation-plan.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rot[0])); w.writeheader(); w.writerows(rot)
    fnd = scan_settings(settings)
    lines = ["# LATCH findings (fictional app)", "", f"Vault model: {'access policies (legacy)' if not vault.get('enableRbacAuthorization') else 'Azure RBAC'}", ""]
    lines += [f"- **{k}** `{n}`: {why}" for k, n, why in fnd]
    lines += ["", f"RBAC plan: {sum(r['action']=='assign' for r in rb)} assignments, {sum(r['action']!='assign' for r in rb)} removed.",
              f"Rotation plan: {len(rot)} secrets, all tested on the test copy first."]
    (ROOT / "out/findings.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
