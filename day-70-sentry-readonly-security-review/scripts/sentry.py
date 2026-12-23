"""SENTRY: turn read-only exports into an evidence log, a short technical brief and a blind-spot list.

    python scripts/sentry.py          # reads data/, writes out/evidence-log.csv, out/technical-brief.md, out/blind-spots.md

Every finding records HOW it is known: verified (seen in an export or portal), client-supplied (the client's admin
ran it), sampled, or not verified. The rules are a teaching model, not Defender for Cloud's engine.
"""
import csv, json, pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA, OUT = ROOT / "data", ROOT / "out"
SEV = {"Critical": 0, "High": 1, "Medium": 2, "Low": 3}
COLS = ["id", "area", "finding", "evidence", "severity", "business_impact", "recommended_fix", "owner",
        "effort", "licence_needed", "status"]


def rows(name):
    with open(DATA / name) as f:
        return list(csv.DictReader(f))


def js(name):
    return json.loads((DATA / name).read_text())


def f(area, finding, evidence, sev, impact, fix, owner="Client IT", effort="< 1 h", lic="None", status="verified"):
    return dict(area=area, finding=finding, evidence=evidence, severity=sev, business_impact=impact,
                recommended_fix=fix, owner=owner, effort=effort, licence_needed=lic, status=status)


def identity():
    out = []
    for r in rows("arg-role-assignments.csv"):
        stale = r["last_signin_days"] and int(r["last_signin_days"]) > 90
        if r["role"] == "Owner" and stale:
            where = f"inherited from {r['inherited_from']}" if r["inherited_from"] else "assigned on the subscription"
            out.append(f("Identity & access", f"Inactive account is Owner of {r['scope']}",
                         f"ARG authorizationresources: {r['principal']} Owner, {where}; last sign-in {r['last_signin_days']} days ago",
                         "Critical", "A former contractor could still delete or copy everything in production.",
                         f"Confirm with the business owner, then remove the assignment at {r['inherited_from'] or r['scope']} (removing it at the subscription won't work if it is inherited).",
                         effort="< 1 h"))
        if "guest" in r["principal_type"].lower() and r["role"] in ("Owner", "Contributor"):
            out.append(f("Identity & access", f"Guest has {r['role']} on {r['scope']}",
                         f"ARG: {r['principal']} ({r['principal_type']}), last sign-in {r['last_signin_days']} days ago",
                         "High", "An outside agency can change resources with no review date.",
                         "Remove, or move to a time-bound access package with an access review.", lic="Entra ID P1 (access reviews need P2 or ID Governance)"))
    owners = [r for r in rows("arg-role-assignments.csv") if r["role"] == "Owner" and r["scope"] == "sub-prod"]
    if len(owners) > 3:
        out.append(f("Identity & access", "More than 3 Owners on sub-prod",
                     f"{len(owners)} Owner assignments (Defender recommendation also Unhealthy)", "High",
                     "Every extra Owner is another account that can take over the subscription.",
                     "Keep 2–3 named Owners; give everyone else Contributor or narrower roles.", effort="1–2 h"))
    users = rows("entra-users.csv")
    ga = [u for u in users if "Global Administrator" in u["admin_roles"] and "Break-glass" not in u["note"]]
    if len(ga) > 1:
        out.append(f("Identity & access", f"{len(ga)} daily-use Global Administrators",
                     "Entra users export: " + ", ".join(u["upn"] for u in ga), "High",
                     "A phished admin mailbox becomes a phished tenant.",
                     "Separate admin accounts, least-privileged roles, PIM if licensed.", lic="Entra ID P2 for PIM"))
    for u in users:
        if u["enabled"] == "true" and u["note"] == "Left the company":
            out.append(f("Identity & access", "Former employee account still enabled",
                         f"{u['upn']}: enabled, last successful sign-in {u['last_successful_signin_days']} days ago (needs Entra ID P1 to read)",
                         "High", "Anyone with the old password can still read mail and files.",
                         "Disable, revoke sessions, convert the mailbox to shared if needed.", owner="Client IT + HR"))
    ca = js("conditional-access.json")
    for p in ca["policies"]:
        if p["state"] != "enabled" and "block" in p["grant"]:
            out.append(f("Identity & access", f"'{p['name']}' is report-only",
                         f"Conditional Access export: state = {p['state']}", "High",
                         "Legacy protocols can still bypass MFA.", "Check the report-only results for 2 weeks, then switch it on.",
                         lic="Entra ID P1"))
        odd = [x for x in p.get("excludeUsers", []) if not x.startswith("bg-")]
        if odd:
            out.append(f("Identity & access", f"Non-emergency exclusion from '{p['name']}'",
                         f"Excluded: {', '.join(odd)}", "Medium",
                         "A shared account without MFA is an easy way in.",
                         "Replace scan-to-email with an SMTP relay or app-only send; remove the exclusion.", effort="2–4 h"))
    return out


def network_data():
    out = []
    for r in rows("arg-network-exposure.csv"):
        if r["source"] == "*" and r["port"] in ("3389", "22", "1433", "3306"):
            out.append(f("Network exposure", f"Port {r['port']} open to the internet on {r['attached_to']}",
                         f"ARG: {r['nsg']}/{r['rule']} source * → public IP {r['public_ip']}", "Critical" if r["port"] in ("3389", "1433") else "High",
                         "Attackers scan these ports constantly; one weak password is enough.",
                         "Remove the rule; use Azure Bastion or just-in-time access.", lic="Bastion or Defender for Servers P2 for JIT (paid)"))
    for r in rows("arg-storage.csv"):
        issues = []
        if r["allow_blob_public_access"] == "true": issues.append("anonymous blob access allowed")
        if r["min_tls"] != "TLS1_2": issues.append(f"minimum TLS {r['min_tls']}")
        if r["allow_shared_key"] == "true": issues.append("shared key access on")
        if issues:
            sev = "High" if "anonymous blob access allowed" in issues else "Medium"
            out.append(f("Data protection", f"Storage account {r['account']}: " + "; ".join(issues),
                         f"ARG resources (microsoft.storage/storageaccounts) properties", sev,
                         "Data can be read with a leaked key or an anonymous link.",
                         "Disable anonymous access, set TLS 1.2, move apps to Entra ID auth then turn off shared key."))
    for r in rows("arg-keyvault-backup-locks.csv"):
        bad = {("purge_protection", "false"): ("Key Vault purge protection off", "High"),
               ("immutability", "Disabled"): ("Recovery Services vault immutability off", "Medium"),
               ("delete_lock", "false"): ("No delete lock on the core resource group", "Low"),
               ("backup_protected", "false"): ("VM has no backup", "Medium")}.get((r["check"], r["value"]))
        if bad:
            out.append(f("Backup & recovery", f"{bad[0]} ({r['resource']})", f"ARG: {r['kind']} {r['check']} = {r['value']}", bad[1],
                         "A deleted or encrypted resource may not be recoverable.", "Turn the setting on (purge protection can't be turned off again)."))
    return out


def m365():
    s = js("m365-settings.json"); out = []
    sp = s["sharepoint"]
    if sp["defaultSharingLinkType"] == "AnonymousAccess" and sp["anonymousLinkExpirationInDays"] == 0:
        out.append(f("Microsoft 365 sharing", "Default link is 'Anyone' and never expires",
                     "SharePoint admin centre (Global Reader): sharing settings", "High",
                     "Files forwarded once stay open to the world.",
                     "Default to 'People in your organisation'; expire Anyone links after 30 days."))
    ex = s["exchange"]
    if ex["outboundSpamAutoForwardingMode"] == "On":
        out.append(f("Exchange Online", "Automatic external forwarding allowed",
                     "Outbound spam policy AutoForwardingMode = On; mailbox forwarding on " + ", ".join(ex["mailboxesWithForwardingSmtpAddress"]),
                     "High", "Mail can leave silently to personal accounts.", "Set AutoForwardingMode = Off; allow named exceptions only."))
    for g in s["appConsent"]["riskyGrants"]:
        out.append(f("Apps & consent", f"User-consented app '{g['app']}' can read mail and all files",
                     f"Graph oauth2PermissionGrants: {', '.join(g['permissions'])}", "High",
                     "A third-party app holds a standing key to company data.",
                     "Revoke the grant; set user consent to 'verified publishers, low-risk permissions' and turn on admin consent requests."))
    cs = js("client-supplied.json")
    for r in cs["inboxRulesForwardingExternally"]:
        out.append(f("Exchange Online", f"Inbox rule forwards externally ({r['mailbox']})",
                     "Get-InboxRule run by the client's admin (Global Reader can't run it)", "High",
                     "Possible sign of a compromised mailbox.", "Check sign-in logs for that mailbox, remove the rule, reset credentials.",
                     status="client-supplied"))
    return out


BLIND = [
    ("Mailbox inbox rules", "Get-InboxRule doesn't work for Global Reader or View-Only Organization Management", "Client admin runs it; mark as client-supplied"),
    ("Microsoft Secure Score in the Defender portal", "Global Reader can't see Secure Score there", "Client admin screenshot, or a Security Reader assignment"),
    ("Last successful sign-in", "Needs Entra ID P1/P2 and AuditLog.Read.All", "If unlicensed: sign-in logs (7 days on free) or client statement"),
    ("Secret values, data contents, inside VMs", "Reader roles never show them, by design", "Client confirms rotation dates and where sensitive data lives"),
    ("Proof that a restore works", "Backup Reader shows coverage, not a successful restore", "Ask for the last restore test, or recommend one"),
    ("OneDrive admin centre", "Doesn't support Global Reader", "Use SharePoint settings (same tenant setting) or the client's admin"),
]


def main():
    OUT.mkdir(exist_ok=True)
    findings = identity() + network_data() + m365()
    findings.sort(key=lambda x: (SEV[x["severity"]], x["area"]))
    for i, x in enumerate(findings, 1):
        x["id"] = f"F{i:02d}"
    with open(OUT / "evidence-log.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=COLS); w.writeheader(); w.writerows(findings)
    counts = {s: sum(1 for x in findings if x["severity"] == s) for s in SEV}
    top = [x for x in findings if x["severity"] in ("Critical", "High")][:5]
    brief = ["# Technical brief (fictional tenant: Fabrikam)", "",
             "Read-only review · Reader, Security Reader, Backup Reader on 2 subscriptions · Global Reader in Microsoft 365", "",
             "## Counts", "", " · ".join(f"{k}: {v}" for k, v in counts.items()), "",
             "## Fix first", ""] + [f"{i}. **{x['finding']}** — {x['recommended_fix']} ({x['id']})" for i, x in enumerate(top, 1)] + [
             "", "## Hand-checked", "", "- sub-prod role assignments at management-group scope (F01, F10)",
             "- vm-app01 NSG effective rules", "", "## Limits", "", "See `blind-spots.md`. Nothing was changed, scanned or probed."]
    (OUT / "technical-brief.md").write_text("\n".join(brief) + "\n")
    bl = ["# What a read-only seat could not show", "", "| Gap | Why | What we did instead |", "|---|---|---|"]
    bl += [f"| {a} | {b} | {c} |" for a, b, c in BLIND]
    (OUT / "blind-spots.md").write_text("\n".join(bl) + "\n")
    print(f"{len(findings)} findings · " + " · ".join(f"{k} {v}" for k, v in counts.items()))
    return findings


if __name__ == "__main__":
    main()
