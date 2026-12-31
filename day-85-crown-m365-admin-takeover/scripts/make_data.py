"""Generate fictional CROWN sample data: a small Microsoft 365 tenant whose only admin has left."""
import csv, pathlib
D = pathlib.Path(__file__).resolve().parents[1] / "data"; D.mkdir(exist_ok=True)
users = [  # upn, display, enabled, licensed, is_employee, mfa_registered, last_signin
    ("jordan.lee@fabrikam.example", "Jordan Lee (left)", True, True, False, True, "2026-09-30"),
    ("pat.rivera@fabrikam.example", "Pat Rivera (owner)", True, True, True, False, "2026-12-29"),
    ("chris.ng@fabrikam.example", "Chris Ng", True, True, True, True, "2026-12-30"),
    ("morgan.diaz@fabrikam.example", "Morgan Diaz", True, True, True, False, "2026-12-28"),
    ("taylor.kim@fabrikam.example", "Taylor Kim", True, True, True, True, "2026-12-30"),
    ("admin@fabrikamllc.onmicrosoft.com", "Setup account (shared password)", True, False, False, False, "2025-02-11"),
    ("scanner@fabrikam.example", "Office scanner", True, True, False, False, "2026-12-30"),
]
with open(D / "users.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["upn", "display_name", "enabled", "licensed", "current_employee", "mfa_registered", "last_signin"]); w.writerows(users)
roles = [
    ("jordan.lee@fabrikam.example", "Global Administrator"),
    ("admin@fabrikamllc.onmicrosoft.com", "Global Administrator"),
    ("jordan.lee@fabrikam.example", "Billing Administrator"),
    ("chris.ng@fabrikam.example", "User Administrator"),
]
with open(D / "role-assignments.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["upn", "role"]); w.writerows(roles)
(D / "requests.md").write_text("""# What the (fictional) owner asked for
- Replace the administrator who left
- Create a new business email account
- Give the owner Global Administrator
- Update user details (job titles, phone numbers, the leaver's mailbox)
- Walk us through it, or do it securely for us
""")
print("data written")
