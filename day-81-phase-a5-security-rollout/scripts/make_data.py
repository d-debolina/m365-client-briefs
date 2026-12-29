"""Generate the fictional Day 81 PHASE sample data (Fabrikam Learning Group, ~750 devices).

Run from the day folder:  python scripts/make_data.py
Everything is fictional: tenant, people, device names, sites and sizes.
"""
import csv, json, pathlib, random

random.seed(81)
DAY = pathlib.Path(__file__).resolve().parents[1]
DATA = DAY / "data"
DATA.mkdir(exist_ok=True)

# ---------- devices.csv : 610 Windows + 140 macOS ----------
DEPTS = ["Finance", "HR", "Admissions", "Teaching", "Research", "IT", "Facilities", "Library"]
SITES = ["North campus", "South campus", "City office"]
rows = []
for i in range(1, 751):
    win = i <= 610
    corp = random.random() < (0.93 if win else 0.88)
    row = {
        "device_id": f"FAB-{'W' if win else 'M'}{i:04d}",
        "platform": "Windows" if win else "macOS",
        "os_version": random.choice(["Windows 11 24H2", "Windows 11 25H2", "Windows 10 22H2"]) if win
                      else random.choice(["macOS 15", "macOS 26", "macOS 14"]),
        "ownership": "Corporate" if corp else "Personal",
        "department": random.choice(DEPTS),
        "site": random.choice(SITES),
        # Windows corporate devices: hardware hash in Autopilot? macOS: assigned in Apple Business Manager?
        "registered_for_zero_touch": "Yes" if corp and random.random() < 0.7 else "No",
        "primary_user": f"user{random.randint(1, 700):03d}@fabrikam-learning.example",
        "pilot_group": "Yes" if random.random() < 0.04 else "No",
    }
    if row["department"] == "IT":
        row["pilot_group"] = "Yes"
    rows.append(row)
with open(DATA / "devices.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]))
    w.writeheader(); w.writerows(rows)

# ---------- plan.csv : the 12-week plan, 'essential' = the 6-week cut ----------
plan = [
    # id, workstream, task, start_week, weeks, depends_on, essential, gate
    ("P01", "Foundation", "Inventory: users, admins, devices, apps, sharing, licences assigned", 1, 1, "", "Y", "G0"),
    ("P02", "Foundation", "Two break-glass accounts (cloud-only, FIDO2), monitored sign-in alert", 1, 1, "", "Y", "G0"),
    ("P03", "Foundation", "Rollback plan, change calendar, comms plan, pilot group named", 1, 1, "", "Y", "G0"),
    ("I01", "Identity", "MFA registration campaign (Authenticator / passkeys)", 2, 2, "P01", "Y", "G1"),
    ("I02", "Identity", "Conditional Access baseline in report-only (block legacy auth, MFA all, admins phishing-resistant)", 2, 1, "P02", "Y", "G1"),
    ("I03", "Identity", "Conditional Access baseline switched On after 7+ days of report-only review", 4, 1, "I01,I02", "Y", "G1"),
    ("I04", "Identity", "PIM: move standing admins to eligible, approval for Global Admin / Privileged Role Admin", 2, 1, "P02", "Y", "G1"),
    ("I05", "Identity", "Risk-based CA (sign-in + user risk) in report-only, then On", 5, 2, "I03", "N", "G3"),
    ("D01", "Devices", "Intune tenant set-up: enrolment restrictions, Apple MDM push certificate, ABM token, Autopilot profiles", 2, 1, "P01", "Y", "G2"),
    ("D02", "Devices", "Compliance policies + security baselines, pilot devices (IT)", 3, 1, "D01", "Y", "G2"),
    ("D03", "Devices", "Windows wave 1-3 enrolment (Autopilot / co-existing devices)", 4, 2, "D02", "Y", "G2"),
    ("D04", "Devices", "macOS wave enrolment (ADE for ABM devices, Company Portal for the rest)", 4, 3, "D02", "N", "G2"),
    ("D05", "Devices", "Require compliant device in Conditional Access (report-only, then On)", 7, 1, "D03,D04,I03", "N", "G3"),
    ("X01", "Defender", "Defender for Endpoint onboarding via Intune (Windows EDR policy, macOS profiles)", 4, 1, "D02", "Y", "G2"),
    ("X02", "Defender", "Defender for Office 365: preset security policies (Standard then Strict for VIPs)", 2, 1, "P01", "Y", "G1"),
    ("X03", "Defender", "Defender XDR: incident queue, alert routing, attack simulation training", 6, 2, "X01,X02", "N", "G3"),
    ("C01", "Purview", "Label taxonomy agreed; labels published to pilot, default label for documents", 5, 1, "P01", "N", "G4"),
    ("C02", "Purview", "Container labels for Teams/SharePoint, default library labels on sensitive sites", 6, 2, "C01", "N", "G4"),
    ("C03", "Purview", "DLP in simulation, then policy tips, then block (staged)", 6, 4, "C01", "N", "G4"),
    ("C04", "Purview", "Insider Risk Management: data leaks policy + Adaptive Protection (pseudonymised)", 10, 1, "C03", "N", "G4"),
    ("C05", "Purview", "eDiscovery (new experience) cases + roles, Audit retention checked", 7, 1, "P01", "N", "G4"),
    ("G01", "Collaboration", "SharePoint / OneDrive / Teams sharing defaults, guest expiry, site ownership", 5, 1, "I03", "Y", "G3"),
    ("B01", "Backup", "Microsoft 365 Backup policies (SharePoint, OneDrive, Exchange) for agreed scope", 4, 1, "P01", "Y", "G3"),
    ("B02", "Backup", "Restore tests: one file, one site, one mailbox, timed and logged", 5, 1, "B01", "Y", "G3"),
    ("H01", "Handover", "As-built documentation, admin training, runbooks", 11, 1, "C02,C04,C05,X03,D05", "N", "G5"),
    ("H02", "Handover", "30-day hypercare starts; support model for 12 months agreed", 12, 1, "H01", "N", "G5"),
    ("H03", "Handover", "Essential-track handover (if the client stops at 6 weeks)", 6, 1, "I03,I04,D03,X01,X02,G01,B02", "Y", "G5"),
]
with open(DATA / "plan.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["id", "workstream", "task", "start_week", "weeks", "depends_on", "essential", "gate"])
    w.writerows(plan)

# ---------- conditional-access.json : staged, report-only first ----------
ca = [
    {"name": "CA01 Block legacy authentication", "state": "enabledForReportingButNotEnforced", "users": "All", "exclude": ["BreakGlass"]},
    {"name": "CA02 Require MFA for all users", "state": "enabledForReportingButNotEnforced", "users": "All", "exclude": ["BreakGlass"]},
    {"name": "CA03 Phishing-resistant MFA for admin roles", "state": "enabledForReportingButNotEnforced", "users": "DirectoryRoles", "exclude": ["BreakGlass"]},
    {"name": "CA04 Secure MFA registration", "state": "enabledForReportingButNotEnforced", "users": "All", "exclude": ["BreakGlass"]},
    {"name": "CA05 Require compliant device (pilot)", "state": "enabledForReportingButNotEnforced", "users": "Pilot", "exclude": ["BreakGlass"]},
    {"name": "CA06 Sign-in risk high: require MFA", "state": "enabledForReportingButNotEnforced", "users": "All", "exclude": ["BreakGlass"]},
]
(DATA / "conditional-access.json").write_text(json.dumps(ca, indent=2))

# ---------- labels.json : secure-by-default taxonomy ----------
labels = {
    "default_document_label": "Confidential\\All staff",
    "default_email_label": "General",
    "labels": [
        {"name": "Public", "encrypt": False},
        {"name": "General", "encrypt": False},
        {"name": "Confidential\\All staff", "encrypt": False, "note": "encryption added in a later milestone"},
        {"name": "Confidential\\Trusted people", "encrypt": True},
        {"name": "Highly confidential\\Named people", "encrypt": True},
    ],
}
(DATA / "labels.json").write_text(json.dumps(labels, indent=2))

# ---------- dlp-stages.json ----------
dlp = [
    {"policy": "DLP-A Student / staff ID numbers shared externally", "stages": [
        {"mode": "simulation", "days": 14}, {"mode": "policy tips", "days": 14}, {"mode": "block with override", "days": 0}]},
    {"policy": "DLP-B Payment card numbers", "stages": [
        {"mode": "simulation", "days": 14}, {"mode": "block", "days": 0}]},
    {"policy": "DLP-C Highly confidential label leaving the tenant", "stages": [
        {"mode": "simulation", "days": 7}, {"mode": "block", "days": 0}]},
]
(DATA / "dlp-stages.json").write_text(json.dumps(dlp, indent=2))

# ---------- backup-scope.csv : what goes into Microsoft 365 Backup ----------
scope = []
for i in range(1, 41):
    scope.append({"type": "SharePoint site", "name": f"site-{i:02d}", "size_gib": round(random.uniform(2, 120), 1),
                  "second_stage_recycle_gib": round(random.uniform(0, 6), 1), "critical": "Yes" if i <= 15 else "No"})
for i in range(1, 121):
    scope.append({"type": "OneDrive", "name": f"onedrive-{i:03d}", "size_gib": round(random.uniform(1, 40), 1),
                  "second_stage_recycle_gib": round(random.uniform(0, 2), 1), "critical": "Yes" if i <= 30 else "No"})
for i in range(1, 81):
    scope.append({"type": "Mailbox", "name": f"mailbox-{i:03d}", "size_gib": round(random.uniform(1, 30), 1),
                  "second_stage_recycle_gib": round(random.uniform(0, 1.5), 1), "critical": "Yes" if i <= 25 else "No"})
with open(DATA / "backup-scope.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(scope[0]))
    w.writeheader(); w.writerows(scope)

# ---------- restore-tests.csv ----------
with open(DATA / "restore-tests.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["test_id", "what", "restore_to", "started", "finished", "result", "notes"])
    w.writerow(["RT1", "One file from site-03 (granular restore)", "new location", "2027-03-10 10:00", "2027-03-10 10:18", "Pass", "file opens, version correct"])
    w.writerow(["RT2", "Whole site site-07 (express restore point)", "new location", "2027-03-10 11:00", "2027-03-10 12:05", "Pass", "permissions checked"])
    w.writerow(["RT3", "Mailbox mailbox-012, one folder", "new folder", "2027-03-10 13:00", "", "", "waiting"])

print("data written to", DATA)
