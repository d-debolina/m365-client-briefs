"""Create the fictional sample data for Day 68 TUNNEL (run once; output is committed)."""
import csv, json, pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
D = ROOT / "data"

devices = [
    # device, user, platform, os_version, ownership, enrolment, enrolled, compliant, last_checkin_days, groups
    ("CFS-IPH-01", "alex.morgan", "iOS", "18.2", "Corporate", "ADE", "yes", "yes", 1, "GRP-PILOT"),
    ("CFS-IPH-02", "sam.taylor", "iOS", "17.6", "Corporate", "ADE", "yes", "no", 2, "GRP-PILOT"),
    ("CFS-IPH-03", "priya.shah", "iOS", "18.1", "Corporate", "ADE", "yes", "yes", 0, "GRP-WAVE1"),
    ("CFS-IPH-04", "tom.reed", "iOS", "16.7", "Corporate", "ADE", "yes", "no", 9, "GRP-WAVE1"),
    ("CFS-IPH-05", "maria.lopez", "iOS", "18.2", "Personal", "UserEnrollment", "yes", "yes", 1, "GRP-WAVE2"),
    ("CFS-IPH-06", "leo.carter", "iOS", "18.0", "Corporate", "none", "no", "no", None, "GRP-WAVE2"),
    ("CFS-IPAD-01", "office.tablet", "iPadOS", "18.2", "Corporate", "ADE", "yes", "yes", 3, "GRP-WAVE1"),
    ("CFS-IPAD-02", "tom.reed", "iPadOS", "17.7", "Corporate", "ADE", "yes", "yes", 1, "GRP-WAVE1"),
    ("CFS-IPAD-03", "workshop.shared", "iPadOS", "18.1", "Corporate", "ADE-userless", "yes", "yes", 2, "GRP-WAVE2"),
    ("CFS-MAC-01", "alex.morgan", "macOS", "15.2", "Corporate", "ADE", "yes", "yes", 0, "GRP-PILOT"),
    ("CFS-MAC-02", "emma.wood", "macOS", "14.7", "Corporate", "ADE", "yes", "no", 4, "GRP-WAVE1"),
    ("CFS-MAC-03", "omar.khan", "macOS", "13.6", "Corporate", "Manual", "yes", "no", 31, "GRP-WAVE2"),
    ("CFS-MAC-04", "sysadmin.ext", "macOS", "15.1", "Corporate", "ADE", "yes", "yes", 0, "GRP-PILOT"),
    ("CFS-AND-01", "nina.park", "Android", "14", "Corporate", "FullyManaged", "yes", "yes", 1, "GRP-WAVE1"),
    ("CFS-AND-02", "jess.cole", "Android", "10", "Corporate", "FullyManaged", "yes", "yes", 2, "GRP-WAVE2"),
    ("CFS-AND-03", "ben.hughes", "Android", "13", "Personal", "WorkProfile", "yes", "no", 6, "GRP-WAVE2"),
    ("CFS-AND-04", "stores.scanner", "Android", "12", "Corporate", "Dedicated", "yes", "yes", 1, "GRP-WAVE2"),
    ("CFS-WIN-01", "accounts.pc", "Windows", "11 24H2", "Corporate", "Autopilot", "yes", "yes", 0, "GRP-WAVE1"),
    ("CFS-WIN-02", "emma.wood", "Windows", "11 23H2", "Corporate", "EntraJoin", "yes", "no", 5, "GRP-WAVE1"),
    ("CFS-WIN-03", "reception.pc", "Windows", "10 22H2", "Corporate", "none", "no", "no", None, "GRP-WAVE2"),
]
with open(D / "devices.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["device", "user", "platform", "os_version", "ownership", "enrolment", "enrolled", "compliant", "last_checkin_days", "rollout_group"])
    for r in devices:
        w.writerow(["" if v is None else v for v in r])

users = [
    ("alex.morgan", "Office manager", "no"), ("sam.taylor", "Service technician", "no"),
    ("priya.shah", "Service technician", "no"), ("tom.reed", "Site lead", "no"),
    ("maria.lopez", "Sales", "no"), ("leo.carter", "Apprentice", "no"),
    ("emma.wood", "Accounts", "no"), ("omar.khan", "Planning", "no"),
    ("nina.park", "Service technician", "no"), ("jess.cole", "Warehouse", "no"),
    ("ben.hughes", "Service technician", "no"), ("sysadmin.ext", "External system administrator", "no"),
    ("bg-admin-01", "Emergency access (break-glass)", "yes"), ("bg-admin-02", "Emergency access (break-glass)", "yes"),
    ("office.tablet", "Shared reception iPad", "no"), ("workshop.shared", "Shared workshop iPad", "no"),
    ("stores.scanner", "Warehouse scanner (dedicated)", "no"), ("accounts.pc", "Accounts PC", "no"),
    ("reception.pc", "Reception PC", "no"),
]
with open(D / "users.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["user", "role", "break_glass"]); w.writerows(users)

profiles = [
    ("iOS - Compliance baseline", "Compliance", "iOS/iPadOS", "GRP-ALL-IOS", "ok", ""),
    ("macOS - Compliance baseline", "Compliance", "macOS", "", "unassigned", "Created but never assigned"),
    ("Android - Compliance", "Compliance", "Android Enterprise", "GRP-ALL-AND", "incomplete", "No minimum OS version, no encryption rule"),
    ("Windows - Compliance", "Compliance", "Windows", "GRP-ALL-WIN", "ok", ""),
    ("iOS - Wi-Fi office", "Configuration", "iOS/iPadOS", "GRP-ALL-IOS", "ok", ""),
    ("macOS - FileVault", "Endpoint security", "macOS", "GRP-ALL-MAC", "error", "2 devices report 'Error': escrow key not set"),
    ("Apple - Enterprise SSO plug-in", "Configuration", "iOS/iPadOS + macOS", "", "missing", "Needed for device-based Conditional Access in Safari and non-MSAL apps"),
    ("Old - iOS restrictions (2023)", "Configuration", "iOS/iPadOS", "GRP-ALL-IOS", "conflict", "Passcode length 4 conflicts with compliance baseline (6)"),
    ("Defender - iOS app", "App", "iOS/iPadOS", "", "missing", "Microsoft Tunnel client ships in the Defender app"),
    ("Defender - Android app", "App", "Android Enterprise", "", "missing", "Microsoft Tunnel client ships in the Defender app"),
]
with open(D / "intune-profiles.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["name", "type", "platform", "assigned_to", "state", "note"]); w.writerows(profiles)

servers = [
    ("fs01", "File server (SMB)", "10.20.0.10", "445/tcp", "All staff"),
    ("erp01", "Order and job management (web)", "10.20.0.20", "443/tcp", "All staff"),
    ("db01", "Database (no direct user access)", "10.20.0.30", "5432/tcp", "Nobody - app only"),
    ("print01", "Print server", "10.20.0.40", "631/tcp", "Office only"),
]
with open(D / "hosted-servers.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["host", "purpose", "private_ip", "port", "who_needs_it"]); w.writerows(servers)
print("sample data written")
