"""HAVEN - Cloud PC remote office helper (fictional data).

    python scripts/haven.py size                        # -> out/sizing-and-cost.md
    python scripts/haven.py check                       # -> out/control-check.md (config/controls.json)
    python scripts/haven.py check --config data/controls-draft.json
    python scripts/haven.py handover                    # -> out/handover-checklist.md

Standard library only. Prices come from data/prices.json (dated): check them before you quote.
"""
import argparse, csv, json, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA, OUT = ROOT / "data", ROOT / "out"
BREAK_GLASS = "GRP-HAVEN-BreakGlass"
CLOUD_PC_APPS = {"Windows 365", "Azure Virtual Desktop"}


def load_csv(name):
    with open(DATA / name, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def load_json(path):
    return json.loads(pathlib.Path(path).read_text(encoding="utf-8"))


# ---------------------------------------------------------------- sizing
def pick_size(user, apps):
    """Smallest Business size whose RAM covers the recommended RAM of what this user runs."""
    need = 4
    for a in apps:
        name = a["app"].lower()
        if "accounting" in name and user["accounting_app"] == "yes":
            need = max(need, int(a["recommended_ram_gb"]))
        if "microsoft 365" in name and user["heavy_excel"] == "yes":
            need = max(need, int(a["recommended_ram_gb"]))
    return "2vCPU/8GB/128GB" if need >= 8 else "2vCPU/4GB/128GB"


def size(prices=None, users=None, apps=None, storage=None):
    prices = prices or load_json(DATA / "prices.json")
    users = users or load_csv("users.csv")
    apps = apps or load_csv("apps.csv")
    storage = storage or load_csv("storage.csv")
    people = [u for u in users if u["group"] != BREAK_GLASS]
    remote = [u for u in people if u["works_on"] == "Cloud PC"]
    rows, cloud = [], 0.0
    for u in remote:
        s = pick_size(u, apps)
        p = prices["w365_business"][s]
        cloud += p
        rows.append((u["display_name"], u["role"], s, p))
    m365 = len(people) * prices["m365_business_premium_yearly"]
    gb = sum(float(s["size_gb"]) for s in storage if s["protect"] == "yes")
    backup = round(gb * prices["m365_backup_per_gb_month"], 2)
    total = round(m365 + cloud + backup, 2)
    return {"rows": rows, "people": len(people), "m365": m365, "cloud": round(cloud, 2),
            "backup_gb": gb, "backup": backup, "total": total, "checked": prices["_checked"]}


def write_size(res):
    lines = ["# HAVEN sizing and monthly cost (fictional office)", "",
             f"_US list prices checked {res['checked']}. Check the official pricing pages before you quote._", "",
             "## Cloud PCs (remote staff only)", "", "| Person | Role | Windows 365 Business size | USD / month |", "|---|---|---|---|"]
    lines += [f"| {n} | {r} | {s} | {p:.2f} |" for n, r, s, p in res["rows"]]
    lines += ["", "## Monthly estimate", "",
              f"- Microsoft 365 Business Premium (paid yearly): {res['people']} people = **${res['m365']:.2f}**",
              f"- Windows 365 Business Cloud PCs: {len(res['rows'])} = **${res['cloud']:.2f}**",
              f"- Microsoft 365 Backup: {res['backup_gb']:.0f} GB protected = **${res['backup']:.2f}** (pay-as-you-go, grows with data)",
              f"- **Total: about ${res['total']:.2f} a month**, before tax", "",
              "Office staff keep their existing (Intune-enrolled) PCs, so they need no Cloud PC licence.",
              "Start small and move a user to a bigger size if the accounting app feels slow (check how your edition changes sizes first)."]
    OUT.mkdir(exist_ok=True)
    (OUT / "sizing-and-cost.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


# ---------------------------------------------------------------- control check
def check(cfg, users=None, apps=None):
    """Return a list of (requirement, status, detail). status: PASS / FAIL / WARN."""
    users = users or load_csv("users.csv")
    apps = apps or load_csv("apps.csv")
    res = []

    def add(req, ok, detail, warn=False):
        res.append((req, "PASS" if ok else ("WARN" if warn else "FAIL"), detail))

    pols = cfg.get("ca_policies", [])
    by_prefix = {p["name"].split(" ")[0]: p for p in pols}

    # R1 secure 24/7 access
    mfa = [p for p in pols if p["grant"] == "mfa" and "All users" in p["include_groups"] and p["state"] == "enabled"]
    add("R1 Secure access: MFA for everyone", bool(mfa), "HAVEN-CA03 on" if mfa else "no enabled MFA policy for all users")
    legacy = [p for p in pols if p["grant"] == "block" and p.get("client_apps")]
    add("R1 Secure access: legacy authentication blocked", bool(legacy),
        "HAVEN-CA04 on" if legacy else "no policy blocks legacy authentication")

    # R2 central files
    add("R2 Central files live in SharePoint, not on a Cloud PC disk", cfg.get("files_location") == "SharePoint",
        f"files_location = {cfg.get('files_location')}")

    # R3 local staff keep working on their own PCs
    ca01 = by_prefix.get("HAVEN-CA01")
    office_hit = ca01 and "GRP-HAVEN-Office" in ca01["include_groups"]
    add("R3 Office staff are not forced onto Cloud PCs", ca01 is not None and not office_hit,
        "CA01 targets the remote group only" if ca01 and not office_hit else "CA01 missing or includes office staff")
    ca02 = by_prefix.get("HAVEN-CA02")
    add("R3 Office PCs must be compliant (Intune)", bool(ca02 and ca02["grant"] == "compliantDevice"),
        "HAVEN-CA02 on" if ca02 else "no compliant-device policy for office staff", warn=True)

    # R4 no copying out
    red = cfg.get("cloud_pc_redirection", {})
    open_ = [k for k in ("clipboard", "drive", "printer", "usb") if red.get(k) != "blocked"]
    add("R4 No copy-out: clipboard, drive, printer and USB redirection blocked", not open_,
        "all blocked" if not open_ else "still allowed: " + ", ".join(open_))
    add("R4 No copy-out: screen capture protection + watermark", cfg.get("screen_capture_protection") and cfg.get("watermarking"),
        "both on" if cfg.get("screen_capture_protection") and cfg.get("watermarking") else "deterrents off", warn=True)
    if ca01:
        missing = CLOUD_PC_APPS - set(ca01["apps_exclude"])
        add("R4 CA01 doesn't lock remote staff out of their own Cloud PC", not missing,
            "Windows 365 + AVD excluded" if not missing else "not excluded: " + ", ".join(sorted(missing)) + " (users would be blocked from connecting)")
        flt = ca01.get("device_filter", {})
        add("R4 CA01 exempts Cloud PCs with a device filter",
            flt.get("mode") == "exclude" and "Cloud PC" in flt.get("rule", ""), flt.get("rule", "no filter"))
    else:
        add("R4 Office 365 only from Cloud PCs for remote staff", False, "HAVEN-CA01 missing")
    add("R4 SharePoint: unmanaged devices get web-only access or none",
        cfg.get("sharepoint_unmanaged_devices") in ("AllowLimitedAccess", "BlockAccess"), cfg.get("sharepoint_unmanaged_devices"))
    add("R4 External sharing is not 'Anyone' / new guests",
        cfg.get("sharepoint_external_sharing") in ("ExistingExternalUserSharingOnly", "Disabled"), cfg.get("sharepoint_external_sharing"))
    add("R4 Automatic forwarding to personal mailboxes is off", cfg.get("outbound_auto_forwarding") == "Off",
        f"outbound spam policy auto-forwarding = {cfg.get('outbound_auto_forwarding')}")
    dlp_locs = {l for p in cfg.get("dlp_policies", []) for l in p["locations"]}
    need = {"Exchange", "SharePoint", "OneDrive"}
    add("R4 DLP covers Exchange, SharePoint and OneDrive", need <= dlp_locs,
        "covered" if need <= dlp_locs else "missing: " + ", ".join(sorted(need - dlp_locs)))
    add("R4 A 'Confidential - Clients' sensitivity label exists",
        any("Confidential" in l for l in cfg.get("sensitivity_labels", [])), ", ".join(cfg.get("sensitivity_labels", [])) or "none", warn=True)

    # R5 accounting app fits
    small = [u["display_name"] for u in users if u["works_on"] == "Cloud PC" and u["accounting_app"] == "yes"
             and pick_size(u, apps).split("/")[1] != "8GB"]
    add("R5 Accounting app users get at least 8 GB RAM", not small, "ok" if not small else ", ".join(small))

    # R6 admin, break-glass and backup
    bad = [p["name"] for p in pols if BREAK_GLASS not in p["exclude_groups"]]
    add("R6 Emergency access accounts excluded from every CA policy", not bad, "ok" if not bad else "not excluded in: " + "; ".join(bad))
    add("R6 Cloud PCs enrolled in Intune (so policies apply)", cfg.get("intune_enrol_new_cloud_pcs") is True,
        str(cfg.get("intune_enrol_new_cloud_pcs")))
    bk = cfg.get("backup", {})
    add("R6 Microsoft 365 Backup on (version history isn't a backup)", bk.get("microsoft_365_backup") is True,
        str(bk.get("microsoft_365_backup")))
    return res


def write_check(res, cfg_name):
    fails = sum(1 for r in res if r[1] == "FAIL")
    warns = sum(1 for r in res if r[1] == "WARN")
    lines = [f"# HAVEN control check - `{cfg_name}`", "",
             f"**{fails} FAIL · {warns} WARN · {len(res) - fails - warns} PASS**", "",
             "| Requirement | Result | Detail |", "|---|---|---|"]
    lines += [f"| {r} | {s} | {d} |" for r, s, d in res]
    OUT.mkdir(exist_ok=True)
    (OUT / "control-check.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return fails, warns


def handover():
    items = [
        "Owner has two emergency access accounts (passwords in the safe, sign-in alert set)",
        "Owner can assign / unassign a Windows 365 licence and restore a Cloud PC to an earlier point",
        "Owner can add a new starter to GRP-HAVEN-Remote or GRP-HAVEN-Office (and knows what each does)",
        "A remote user tried to copy a file and text out of the Cloud PC, and it was blocked (screenshot kept)",
        "A remote user tried to open SharePoint from a personal laptop browser: web-only, no download",
        "A test email with a fake client tax number to a personal address was blocked by DLP",
        "Accounting app opened, a company file restored from backup, and the vendor's licence terms checked",
        "Microsoft 365 Backup policy covers every site, OneDrive and mailbox; one test restore done",
        "Monthly cost sheet matches the Microsoft 365 admin center bill",
        "One-page 'how to connect' guide sent to each remote user (Windows App, MFA, what to do if stuck)",
    ]
    lines = ["# HAVEN handover checklist", ""] + [f"- [ ] {i}" for i in items]
    OUT.mkdir(exist_ok=True)
    (OUT / "handover-checklist.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["size", "check", "handover"])
    ap.add_argument("--config", default=str(ROOT / "config" / "controls.json"))
    a = ap.parse_args(argv)
    if a.cmd == "size":
        r = size(); write_size(r)
        print(f"{len(r['rows'])} Cloud PCs · about ${r['total']:.2f}/month -> out/sizing-and-cost.md")
    elif a.cmd == "check":
        res = check(load_json(a.config))
        f, w = write_check(res, pathlib.Path(a.config).name)
        print(f"{f} FAIL · {w} WARN -> out/control-check.md")
        return 1 if f else 0
    else:
        handover(); print("-> out/handover-checklist.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
