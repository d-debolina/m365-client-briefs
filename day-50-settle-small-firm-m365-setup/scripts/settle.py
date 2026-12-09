"""SETTLE: plan, check and document a small-firm Microsoft 365 setup (offline).

  python scripts/settle.py preflight   # licence, DNS, porting, laptops, admin checks -> exit 1 if blockers
  python scripts/settle.py dns         # DNS records for the new domain (SPF, DKIM, DMARC stages)
  python scripts/settle.py checklist   # test checklist -> out/test-checklist.md
  python scripts/settle.py handover    # handover write-up -> out/handover.md

Facts checked on Microsoft Learn on 9 Dec 2026 (see README). Fictional firm and domains.
"""
import argparse, json, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
CA_LICENCES = {"Microsoft 365 Business Premium", "Microsoft 365 E3", "Microsoft 365 E5", "Entra ID P1 add-on"}
INTUNE_LICENCES = {"Microsoft 365 Business Premium", "Microsoft 365 E3", "Microsoft 365 E5", "Intune Plan 1 add-on"}


def load(path=None):
    return json.loads(pathlib.Path(path or ROOT / "data" / "tenant.json").read_text())


def preflight(t):
    lic = t.get("planned_licence") or t["licence"]
    out = []
    def add(level, area, msg):
        out.append({"level": level, "area": area, "msg": msg})
    if lic not in CA_LICENCES:
        add("BLOCK", "identity", f"{lic} has no Conditional Access (needs Entra ID P1). Use security defaults, or upgrade.")
    if lic not in INTUNE_LICENCES:
        add("BLOCK", "devices", f"{lic} has no Intune. Business Premium includes Intune Plan 1.")
    if t["licence"] != lic:
        add("INFO", "licensing", f"Upgrade {t['licence']} -> {lic} before identity and device steps.")
    if len(t["emergency_accounts"]) < 2:
        add("BLOCK", "identity", "Create 2 cloud-only emergency access accounts (*.onmicrosoft.com) before any CA policy.")
    gas = [u["alias"] for u in t["users"] if "Global Administrator" in u["admin_roles"]]
    if len(gas) > 1:
        add("WARN", "identity", f"{len(gas)} daily users are Global Admins ({', '.join(gas)}). Give them narrower roles; keep GA for emergency accounts.")
    if not t["dns"]["access"]:
        add("BLOCK", "dns", "No access to the DNS host.")
    if t["dns"].get("existing_spf", "").count("v=spf1") > 1:
        add("BLOCK", "dns", "More than one SPF record.")
    for lt in t["laptops"]:
        if not lt["os"].startswith("Windows 11"):
            add("WARN", "devices", f"{lt['id']} runs {lt['os']}: Windows 10 support has ended (paid ESU only); upgrade to Windows 11 before enrolling.")
        if not lt["local_admin_known"]:
            add("BLOCK", "devices", f"{lt['id']}: no known local admin; needed to join the laptop to Entra ID.")
    ph = t["phone"]
    if ph["mode"] == "port" and not ph["carrier_account_docs"]:
        add("BLOCK", "phone", "Porting needs the current carrier account details and billing number to match exactly; collect them (Canada: allow 10+ days).")
    if ph["auto_attendant"]:
        add("INFO", "phone", "Auto attendant needs a resource account with the free Teams Phone Resource Account licence.")
    if t.get("send_as_others"):
        add("WARN", "dns", f"Other services send as the old domain ({', '.join(t['send_as_others'])}); add them to the new domain's SPF/DKIM too.")
    return out


def dns_records(t, dmarc_stage="none"):
    d, init = t["new_domain"], t["tenant_initial_domain"].split(".")[0]
    rua = f"mailto:dmarc-reports@{d}"
    extra = " ".join(f"include:{s}" for s in t.get("send_as_others", []))
    spf = f"v=spf1 include:spf.protection.outlook.com {extra} -all".replace("  ", " ")
    return [
        ("TXT", "@", "MS=msXXXXXXXX  (verification value from the admin center)"),
        ("MX", "@", f"{d.replace('.', '-')}.mail.protection.outlook.com  (copy exact value from the admin center)"),
        ("CNAME", "autodiscover", "autodiscover.outlook.com"),
        ("TXT", "@", spf),
        ("CNAME", "selector1._domainkey", "copy from Defender portal / Get-DkimSigningConfig (new domains: *.dkim.mail.microsoft)"),
        ("CNAME", "selector2._domainkey", "copy from Defender portal / Get-DkimSigningConfig"),
        ("TXT", "_dmarc", f"v=DMARC1; p={dmarc_stage}; pct=100; rua={rua}"),
    ]


def checklist(t):
    d, old = t["new_domain"], t["old_domain"]
    lines = [f"# SETTLE test checklist – {t['firm']}", ""]
    for u in t["users"]:
        lines += [f"- [ ] {u['name']}: signs in as {u['alias']}@{d} with MFA",
                  f"- [ ] {u['name']}: mail to {u['alias']}@{old} still arrives (alias)",
                  f"- [ ] {u['name']}: new mail goes out from {u['alias']}@{d}; old mail history visible"]
    lines += ["- [ ] Message header from an external mailbox shows spf=pass, dkim=pass, dmarc=pass",
              "- [ ] Legacy authentication sign-in is blocked (CA report-only results reviewed, then On)",
              "- [ ] Emergency access accounts sign in and trigger an alert",
              *[f"- [ ] {lt['id']} shows in Intune as compliant, BitLocker on" for lt in t["laptops"]],
              f"- [ ] SharePoint site '{t['sharepoint']['site']}': each folder opens for the right people only",
              f"- [ ] External sharing is '{t['sharepoint']['external_sharing']}'; an 'Anyone' link cannot be created",
              f"- [ ] Call {t['phone']['office_number']}: auto attendant answers, options route correctly",
              "- [ ] After hours: caller reaches shared voicemail; message arrives in the group mailbox",
              "- [ ] OneDrive links shared before the UPN change re-shared (they break when the UPN changes)"]
    return "\n".join(lines) + "\n"


def handover(t):
    gas = [u["name"] for u in t["users"] if "Global Administrator" in u["admin_roles"]]
    rec = dns_records(t)
    lines = [f"# What was configured – {t['firm']}", "",
             f"**Licence:** {t.get('planned_licence') or t['licence']}", "",
             "## Email and domain",
             f"- Primary domain for all users: `{t['new_domain']}`; old addresses kept as aliases (`{t['old_domain']}`).",
             "- DNS records:"] + [f"  - `{r[0]}` `{r[1]}` → `{r[2]}`" for r in rec] + [
             "- DMARC starts at p=none; move to quarantine after 2–4 weeks of clean reports, then reject.", "",
             "## Sign-in and admin",
             "- Conditional Access: MFA for all users, phishing-resistant MFA for admins, legacy authentication blocked (started in report-only).",
             f"- Emergency access: 2 cloud-only accounts, excluded from CA, sign-in alert. Daily Global Admins before: {', '.join(gas) or 'none'}; now narrower roles.",
             "", "## Devices",
             "- Intune automatic enrollment on; laptops joined to Entra ID from Settings > Accounts > Access work or school (no reset).",
             "", "## Files",
             f"- SharePoint site '{t['sharepoint']['site']}' with folders: {', '.join(t['sharepoint']['folders'])}.",
             f"- External sharing: {t['sharepoint']['external_sharing']}.",
             "", "## Phone",
             f"- Office line {t['phone']['office_number']} ({t['phone']['mode']}), auto attendant on a resource account, shared voicemail to '{t['phone']['shared_voicemail_group']}'.",
             "", "## Things to know",
             "- OneDrive URLs changed with the new usernames: re-share old OneDrive links.",
             "- Review: emergency account test every 90 days; DMARC reports monthly."]
    return "\n".join(lines) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["preflight", "dns", "checklist", "handover"])
    ap.add_argument("--config")
    ap.add_argument("--dmarc", default="none", choices=["none", "quarantine", "reject"])
    a = ap.parse_args(argv)
    t = load(a.config)
    if a.cmd == "preflight":
        res = preflight(t)
        for r in res:
            print(f"{r['level']:5} {r['area']:9} {r['msg']}")
        return 1 if any(r["level"] == "BLOCK" for r in res) else 0
    if a.cmd == "dns":
        for typ, host, val in dns_records(t, a.dmarc):
            print(f"{typ:5} {host:22} {val}")
        return 0
    out = ROOT / "out" / ("test-checklist.md" if a.cmd == "checklist" else "handover.md")
    out.write_text(checklist(t) if a.cmd == "checklist" else handover(t))
    print(f"-> {out.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
