"""Create fictional OR scheduling data for Day 74 SCRUB.

No real people or patients: surgeons are invented, PatientRef is a made-up pseudonymous code, the domain is .example.
Run: python scripts/make_data.py
"""
import csv, pathlib, random

ROOT = pathlib.Path(__file__).resolve().parents[1]
DOM = "fabrikamhealth.example"
SURGEONS = ["a.rivera", "b.okafor", "c.lindqvist", "d.moreau", "e.tanaka", "f.haddad", "g.novak", "h.silva",
            "i.kowalski", "j.mensah"]
PROCS = ["Knee arthroscopy", "Laparoscopic cholecystectomy", "Hernia repair", "Cataract surgery", "Hip replacement",
         "Tonsillectomy", "Carpal tunnel release", "Appendectomy"]
DAYS = ["2027-05-10", "2027-05-11", "2027-05-12"]
THEATRES = ["OR-1", "OR-2", "OR-3"]
COLS = ["CaseID", "Date", "Theatre", "StartTime", "Surgeon", "Procedure", "PatientRef", "DurationMin",
        "SuggestedArrival", "ConfirmedArrival", "Status"]


def write(name, rows, cols=COLS):
    with (ROOT / "data" / name).open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)


def main():
    random.seed(74)
    write("roster.csv", [{"Email": f"{s}@{DOM}", "Role": "Surgeon"} for s in SURGEONS]
          + [{"Email": f"anaesthesia.lead@{DOM}", "Role": "Anesthesiologist"},
             {"Email": f"or.admin1@{DOM}", "Role": "Admin"}, {"Email": f"or.admin2@{DOM}", "Role": "Admin"}],
          ["Email", "Role"])
    rows, n = [], 1
    for d in DAYS:
        for t in THEATRES:
            for start in ["08:00", "10:30", "13:30"]:
                s = SURGEONS[(n - 1) % len(SURGEONS)]
                rows.append({"CaseID": f"OR-{n:04d}", "Date": d, "Theatre": t, "StartTime": start,
                             "Surgeon": f"{s}@{DOM}", "Procedure": random.choice(PROCS),
                             "PatientRef": f"PT-{random.randint(1000, 9999)}", "DurationMin": "",
                             "SuggestedArrival": "", "ConfirmedArrival": "", "Status": "Scheduled"})
                n += 1
    write("master-import-1.csv", rows)

    # Second export from the admins' master workbook: 1 cancellation, 1 reassignment, 1 new case,
    # 1 time change, 1 row pasted twice, 1 new row that looks like an existing case under a new ID.
    v2 = [dict(r) for r in rows]
    v2[3]["Status"] = "Cancelled"
    v2[5]["Surgeon"] = f"j.mensah@{DOM}"
    v2[7]["StartTime"] = "11:00"
    v2.append({"CaseID": "OR-0028", "Date": "2027-05-12", "Theatre": "OR-3", "StartTime": "16:00",
               "Surgeon": f"c.lindqvist@{DOM}", "Procedure": "Hernia repair", "PatientRef": "PT-4242",
               "DurationMin": "", "SuggestedArrival": "", "ConfirmedArrival": "", "Status": "Scheduled"})
    v2.append(dict(v2[10]))
    lookalike = dict(v2[12])
    lookalike["CaseID"] = "OR-0029"
    v2.append(lookalike)
    write("master-import-2.csv", v2)

    s1, s2 = f"{SURGEONS[0]}@{DOM}", f"{SURGEONS[1]}@{DOM}"
    write("change-requests.csv", [
        {"RequestID": "R-01", "CaseID": "OR-0001", "RequestedBy": s1, "Field": "DurationMin", "NewValue": "75"},
        {"RequestID": "R-02", "CaseID": "OR-0001", "RequestedBy": s1, "Field": "SuggestedArrival", "NewValue": "06:45"},
        {"RequestID": "R-03", "CaseID": "OR-0002", "RequestedBy": s1, "Field": "DurationMin", "NewValue": "60"},
        {"RequestID": "R-04", "CaseID": "OR-0001", "RequestedBy": s1, "Field": "Theatre", "NewValue": "OR-2"},
        {"RequestID": "R-05", "CaseID": "OR-0001", "RequestedBy": f"anaesthesia.lead@{DOM}",
         "Field": "ConfirmedArrival", "NewValue": "07:00"},
        {"RequestID": "R-06", "CaseID": "OR-0002", "RequestedBy": s2, "Field": "DurationMin", "NewValue": "900"},
        {"RequestID": "R-07", "CaseID": "OR-0004", "RequestedBy": f"d.moreau@{DOM}", "Field": "DurationMin",
         "NewValue": "45"},
        {"RequestID": "R-08", "CaseID": "OR-0002", "RequestedBy": s2, "Field": "SuggestedArrival", "NewValue": "09:15"},
    ], ["RequestID", "CaseID", "RequestedBy", "Field", "NewValue"])
    print("wrote roster, 2 master imports, change requests")


if __name__ == "__main__":
    main()
