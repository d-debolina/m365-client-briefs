"""Create the fictional sample data for Day 69 PANEL (run once; output is committed)."""
import csv, pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
D = ROOT / "data"
D.mkdir(exist_ok=True)

# One row per interviewer per interview (this is the SharePoint "Interviews" list).
interviews = [
    # interview_id, candidate, role, stage, hiring_manager, interviewer, interview_end (UTC)
    ("INT-1001", "Candidate A", "Service Desk Analyst", "First interview", "olivia.grant", "ravi.menon", "2027-03-01T10:00"),
    ("INT-1001", "Candidate A", "Service Desk Analyst", "First interview", "olivia.grant", "hannah.lee", "2027-03-01T10:00"),
    ("INT-1002", "Candidate B", "Service Desk Analyst", "First interview", "olivia.grant", "ravi.menon", "2027-03-01T14:00"),
    ("INT-1002", "Candidate B", "Service Desk Analyst", "First interview", "olivia.grant", "hannah.lee", "2027-03-01T14:00"),
    ("INT-1003", "Candidate C", "Service Desk Analyst", "First interview", "olivia.grant", "ravi.menon", "2027-03-02T09:00"),
    ("INT-1003", "Candidate C", "Service Desk Analyst", "First interview", "olivia.grant", "hannah.lee", "2027-03-02T09:00"),
    ("INT-2001", "Candidate D", "Payroll Specialist", "Final interview", "marcus.boyd", "elena.ruiz", "2027-03-02T11:00"),
    ("INT-2001", "Candidate D", "Payroll Specialist", "Final interview", "marcus.boyd", "james.ofori", "2027-03-02T11:00"),
    ("INT-2001", "Candidate D", "Payroll Specialist", "Final interview", "marcus.boyd", "marcus.boyd", "2027-03-02T11:00"),
    ("INT-2002", "Candidate E", "Payroll Specialist", "Final interview", "marcus.boyd", "elena.ruiz", "2027-03-03T15:00"),
    ("INT-2002", "Candidate E", "Payroll Specialist", "Final interview", "marcus.boyd", "james.ofori", "2027-03-03T15:00"),
    ("INT-2002", "Candidate E", "Payroll Specialist", "Final interview", "marcus.boyd", "marcus.boyd", "2027-03-03T15:00"),
]
with open(D / "interviews.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["interview_id", "candidate", "role", "stage", "hiring_manager", "interviewer", "interview_end_utc"])
    w.writerows(interviews)

# What came back through Microsoft Forms (this is the SharePoint "InterviewFeedback" list after the capture flow).
feedback = [
    # interview_id, interviewer, submitted (UTC), technical, communication, culture_add, recommendation, notes
    ("INT-1001", "ravi.menon", "2027-03-01T12:10", 4, 5, 4, "Hire", "Clear troubleshooting steps; asked good questions about the ticket queue."),
    ("INT-1001", "hannah.lee", "2027-03-02T08:30", 4, 4, 5, "Hire", "Calm with the angry-caller role play."),
    ("INT-1002", "ravi.menon", "2027-03-01T16:00", 2, 3, 3, "No hire", "Struggled with the password-reset scenario."),
    ("INT-1003", "ravi.menon", "2027-03-02T10:15", 3, 4, 4, "Hold", "Good attitude; light on Microsoft 365 admin."),
    ("INT-1003", "hannah.lee", "2027-03-02T11:00", 4, 4, 4, "Hire", "Would grow quickly with a mentor."),
    ("INT-2001", "elena.ruiz", "2027-03-02T13:00", 5, 4, 4, "Strong hire", "Knew the month-end payroll checks in detail."),
    ("INT-2001", "james.ofori", "2027-03-03T09:00", 4, 4, 3, "Hire", "Solid; wants a hybrid role."),
    ("INT-2002", "elena.ruiz", "2027-03-03T17:20", 3, 3, 4, "Hold", "Fine on process, unsure on the system migration."),
]
with open(D / "feedback-responses.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["interview_id", "interviewer", "submitted_utc", "technical", "communication", "culture_add", "recommendation", "notes"])
    w.writerows(feedback)
print("sample data written")
