"""ATTIC decision matrix: where should each public folder go?

Rules (first match wins), reasons are written next to each verdict:
 1. Not modified for 2+ years                         -> Archive (export to PST / archive tool, then lock)
 2. Mail-enabled                                      -> Shared mailbox (keep the exact SMTP address)
 3. Calendar                                          -> Shared mailbox calendar (needed if an app writes to it)
 4. Contacts / tasks                                  -> Shared mailbox (Groups batch migration only takes mail + calendar)
 5. Custom roles or subfolders with partial access    -> SharePoint library (folder-level permissions)
 6. Everything else (team discussion, owner/member OK) -> Microsoft 365 Group (batch migration, under 25 GB)

Run: python scripts/classify.py  -> out/decision-matrix.csv and out/summary.md
"""
import csv, datetime, pathlib

HERE = pathlib.Path(__file__).resolve().parents[1]
TODAY = datetime.date(2026, 12, 1)
GROUP_MAX_MB = 25 * 1024   # Microsoft recommends under 25 GB per group for public folder batch migration


def verdict(r):
    last = datetime.date.fromisoformat(r["LastModified"])
    size = float(r["SizeMB"])
    mail = str(r["MailEnabled"]).lower() == "true"
    custom = str(r["CustomRoles"]).lower() == "true"
    cls = r["FolderClass"]
    if (TODAY - last).days > 730:
        return "Archive", "no changes for 2+ years"
    if mail:
        return "Shared mailbox", "mail-enabled: move the address, keep routing rules"
    if cls == "IPF.Appointment":
        return "Shared mailbox calendar", "calendar; check the writer for EWS first"
    if cls in ("IPF.Contact", "IPF.Task"):
        return "Shared mailbox", "contacts/tasks aren't supported by the Groups batch migration"
    if custom:
        return "SharePoint library", "custom roles / partial access; Groups only have owners and members"
    if size > GROUP_MAX_MB:
        return "SharePoint library", "too big for one group"
    return "Microsoft 365 Group", "simple membership; batch migration"


def run():
    with open(HERE / "data" / "public-folders.csv", newline="") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        r["Target"], r["Reason"] = verdict(r)
    out = HERE / "out"; out.mkdir(exist_ok=True)
    with open(out / "decision-matrix.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["FolderPath", "FolderClass", "SizeMB", "MailEnabled", "PrimarySmtp", "LastModified", "Target", "Reason"],
                           extrasaction="ignore")
        w.writeheader(); w.writerows(rows)
    lines = ["# ATTIC summary", "", "| Target | Folders | Size (GB) |", "|---|---|---|"]
    for t in sorted({r["Target"] for r in rows}):
        sel = [r for r in rows if r["Target"] == t]
        lines.append(f"| {t} | {len(sel)} | {sum(float(r['SizeMB']) for r in sel)/1024:.1f} |")
    keep = [r["PrimarySmtp"] for r in rows if r["PrimarySmtp"]]
    lines += ["", f"Addresses to keep exactly: {len(keep)}", *[f"- `{a}`" for a in keep]]
    (out / "summary.md").write_text("\n".join(lines) + "\n")
    return rows


if __name__ == "__main__":
    rows = run()
    print((HERE / "out" / "summary.md").read_text())
