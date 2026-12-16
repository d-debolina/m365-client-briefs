import pathlib, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))
import roster  # noqa: E402


def test_audit_catches_the_dangerous_ones():
    f = roster.audit()
    rules = [x[0] for x in f]
    assert rules.count("F02") == 2          # two Anyone links
    assert rules.count("F01") == 1          # Everyone except external users
    assert {x[3] for x in f if x[0] == "F05"} == {"kai.berg@fabrikam-health.example", "lee.santos@fabrikam-health.example"}


def test_leavers_get_no_groups():
    members = roster.memberships(roster.read("staff.csv"))
    assert not any("kai.berg" in m[1] or "lee.santos" in m[1] for m in members)


def test_only_groups_are_granted_on_target_sites():
    for g in roster.read("target_access.csv"):
        assert g["entra_group"].startswith("ROSTER-")


def test_clinical_site_is_clinical_only_after_restructure():
    _, diff, _ = roster.plan()
    after = {(u, s): a for u, _, s, _, a, _ in diff}
    assert after[("blake.ortiz@fabrikam-health.example", "ClinicalOps")] == "-"
    assert after[("gray.okafor@fabrikam-health.example", "ClinicalOps")] == "Edit"


def test_mover_swaps_groups():
    rows = roster.jml()
    casey = [(r[3], r[4]) for r in rows if r[1].startswith("casey.ng")]
    assert ("Add to group", "ROSTER-Billing-Members") in casey
    assert ("Remove from group", "ROSTER-Intake-Members") in casey
