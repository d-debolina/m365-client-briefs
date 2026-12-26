import pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import chalk  # noqa: E402

R = chalk.run()


def test_all_pages_are_read():
    assert R["pages"] == 8 and len(R["rows"]) == len(R["clean"]) + len(R["quarantine"])


def test_bad_rows_are_quarantined_with_a_reason_not_dropped():
    reasons = {q["reason"] for q in R["quarantine"]}
    assert len(R["quarantine"]) == 8
    assert {"duplicate attendanceId", "unknown pupil", "session date in the future"} <= reasons


def test_fact_keys_all_exist_in_dimensions():
    dims = R["dims"]
    pupils = {p["PupilKey"] for p in dims["dim_pupil"]}
    acts = {a["ActivityKey"] for a in dims["dim_activity"]}
    dates = {d["DateKey"] for d in dims["dim_date"]}
    assert all(f["PupilKey"] in pupils and f["ActivityKey"] in acts and f["DateKey"] in dates for f in R["fact"])


def test_rls_scopes_are_nested_and_unmapped_users_see_nothing():
    rls = R["rls"]
    total = rls["programme.lead@chalk.example"]
    assert rls["head.alder@alder.example"] < rls["north.lead@chalk.example"] < total
    schools, activities, security = R["ctx"]
    assert chalk.visible(R["fact"], "someone.else@chalk.example", security, schools, activities) == []


def test_funder_sees_no_rows_only_suppressed_aggregates():
    assert R["rls"]["funder@fabrikamfoundation.example"] == 0
    values = [row["Participants"] for row in R["funder"]]
    assert "<5" in values and all(v == "<5" or int(v) >= 5 for v in values)


def test_rerun_gives_the_same_numbers():
    again = chalk.run()
    assert sum(f["Hours"] for f in again["fact"]) == sum(f["Hours"] for f in R["fact"])
