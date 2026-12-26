"""Generate CHALK synthetic data: a paged JSON "API" export of activity attendance for a schools programme.

All data is synthetic. Pupils are pseudonymous IDs only (no names, no dates of birth), schools and partners
are invented. A few rows are broken on purpose so the data quality checks have something to find.
Run: python scripts/make_data.py
"""
import csv, json, pathlib, random
from datetime import date, timedelta

ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA, API = ROOT / "data", ROOT / "data" / "api"
API.mkdir(parents=True, exist_ok=True)
rnd = random.Random(76)

areas = ["North", "Central", "South"]
schools = [(f"SCH-{i:02d}", f"{n} Academy", areas[(i - 1) // 4])
           for i, n in enumerate(["Alder", "Birch", "Cedar", "Elm", "Hazel", "Larch", "Maple", "Oak",
                                   "Pine", "Rowan", "Willow", "Yew"], start=1)]
partners = [("PRT-1", "Contoso Sports Trust"), ("PRT-2", "Fabrikam Arts"), ("PRT-3", "Northwind Coding Club")]
activities = [("ACT-01", "Football", "Sport", "PRT-1"), ("ACT-02", "Netball", "Sport", "PRT-1"),
              ("ACT-03", "Climbing", "Sport", "PRT-1"), ("ACT-04", "Drama", "Arts", "PRT-2"),
              ("ACT-05", "Choir", "Arts", "PRT-2"), ("ACT-06", "Animation", "Arts", "PRT-2"),
              ("ACT-07", "Coding", "STEM", "PRT-3"), ("ACT-08", "Robotics", "STEM", "PRT-3")]

pupils = []
for i in range(1, 361):
    s = schools[(i - 1) % len(schools)][0]
    pupils.append((f"PUP-{i:04d}", s, rnd.choice([7, 8, 9, 10, 11]), "Y" if rnd.random() < 0.35 else "N"))


def write(name, header, rows):
    with open(DATA / name, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


write("schools.csv", ["SchoolID", "SchoolName", "Area"], schools)
write("partners.csv", ["PartnerID", "PartnerName"], partners)
write("activities.csv", ["ActivityID", "ActivityName", "Category", "PartnerID"], activities)
write("pupils.csv", ["PupilID", "SchoolID", "YearGroup", "TargetGroup"], pupils)

# Attendance records: one per pupil per session, autumn + spring terms
start = date(2026, 9, 7)
rows, n = [], 0
for p, s, yg, tg in pupils:
    for a in rnd.sample(activities, rnd.choice([1, 1, 2, 3])):
        for _ in range(rnd.randint(3, 9)):
            n += 1
            day = start + timedelta(days=rnd.randint(0, 150))
            if day.weekday() >= 5:
                day -= timedelta(days=2)
            rows.append({"attendanceId": f"ATT-{n:05d}", "pupilId": p, "schoolId": s, "activityId": a[0],
                         "sessionDate": day.isoformat(), "hours": rnd.choice([1, 1, 1.5, 2])})

# Deliberate problems for the DQ checks
rows.append(dict(rows[10]))                                     # exact duplicate
rows.append(dict(rows[20]))                                     # exact duplicate
rows.append({**rows[30], "attendanceId": "ATT-90001", "pupilId": "PUP-9999"})   # unknown pupil
rows.append({**rows[40], "attendanceId": "ATT-90002", "hours": -1})             # negative hours
rows.append({**rows[50], "attendanceId": "ATT-90003", "hours": 9})              # implausible session
rows.append({**rows[60], "attendanceId": "ATT-90004", "sessionDate": "2027-12-01"})  # future date
rows.append({**rows[70], "attendanceId": "ATT-90005", "activityId": None})       # missing activity
rows.append({**rows[80], "attendanceId": "ATT-90006", "schoolId": "SCH-03"})     # school doesn't match pupil

# Paged like a typical REST API: {"value": [...], "nextLink": "page-2.json"}
size = 500
for f in API.glob("page-*.json"):
    f.unlink()
pages = [rows[i:i + size] for i in range(0, len(rows), size)]
for i, chunk in enumerate(pages, start=1):
    body = {"value": chunk, "nextLink": f"page-{i + 1}.json" if i < len(pages) else None}
    (API / f"page-{i}.json").write_text(json.dumps(body))

# Who sees what (dynamic RLS mapping table). Fictional accounts.
security = [
    ("programme.lead@chalk.example", "Programme", "ALL"),
    ("analyst@chalk.example", "Programme", "ALL"),
    ("north.lead@chalk.example", "Area", "North"),
    ("south.lead@chalk.example", "Area", "South"),
    ("head.alder@alder.example", "School", "SCH-01"),
    ("head.pine@pine.example", "School", "SCH-09"),
    ("coach@contososports.example", "Partner", "PRT-1"),
    ("funder@fabrikamfoundation.example", "Funder", "AGGREGATE"),
]
write("security.csv", ["UserPrincipalName", "Audience", "Scope"], security)
print(f"{len(rows)} attendance rows in {len(pages)} pages; {len(pupils)} pupils; {len(schools)} schools")
