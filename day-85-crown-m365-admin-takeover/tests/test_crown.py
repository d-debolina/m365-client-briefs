import pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import crown

users, roles = crown.load("users.csv"), crown.load("role-assignments.csv")
kinds = {k for k, _, _ in crown.findings(users, roles)}

def test_leaver_with_roles_is_flagged():
    assert "leaver-has-role" in kinds

def test_shared_setup_account_is_flagged():
    assert "shared-admin" in kinds and "admin-without-mfa" in kinds

def test_missing_break_glass_is_flagged():
    assert "no-break-glass" in kinds

def test_target_has_fewer_than_five_global_admins_and_two_break_glass():
    ga = [r for r in crown.TARGET if r[1] == crown.GA]
    assert len(ga) < 5 and sum(r[0].startswith("breakglass") for r in ga) == 2

def test_new_admins_come_before_removing_the_leaver():
    p = crown.plan()
    assert p.index(next(s for s in p if s.startswith("Create pat.admin"))) < p.index(next(s for s in p if "remove Global Administrator" in s))

def test_lockout_guard():
    assert crown.ga_count_never_zero([+2, +1, -1, -1])
    assert not crown.ga_count_never_zero([-1, +1])
