import pathlib, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))
import guard  # noqa: E402

POL, ROLES, PEOPLE, SIGNINS = guard.load()
ROWS = guard.simulate(POL, ROLES, PEOPLE, SIGNINS)


def outcome(signin, policy):
    return next((r["outcome"] for r in ROWS if r["signin"] == signin and r["policy"] == policy), None)


def test_baseline_lints_clean():
    assert not [i for i in guard.lint(POL) if i[0] == "BLOCK"]


def test_existing_tenant_policies_are_flagged():
    existing, *_ = guard.load(policy_dir="data/existing-policies")
    msgs = [m for lvl, _, m in guard.lint(existing) if lvl == "BLOCK"]
    assert sum("break-glass" in m for m in msgs) == 2


def test_break_glass_never_touched():
    assert not [r for r in ROWS if r["upn"].startswith("bg-")]


def test_legacy_auth_blocked_for_copier_and_activesync():
    assert outcome("S10", "CA000") == "BLOCK"
    assert outcome("S07", "CA000") == "BLOCK"


def test_admin_with_authenticator_needs_phishing_resistant():
    assert outcome("S01", "CA002").startswith("NEEDS Phishing-resistant")
    assert outcome("S03", "CA002") == "PASS"  # helpdesk admin has a FIDO2 key


def test_device_code_flow_blocked_except_rooms():
    assert outcome("S13", "CA003") == "BLOCK"
    assert outcome("S12", "CA003") is None


def test_guest_policy_only_hits_guests():
    assert {r["upn"] for r in ROWS if r["policy"] == "CA005"} == {"partner@fabrikam.example", "auditor@northwind.example"}
