import pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import scrub  # noqa: E402


def result(rid):
    _, _, results = scrub.run()
    return next(r for r in results if r[0] == rid)[5:]


def test_no_duplicate_cases_after_two_imports():
    master, log, _ = scrub.run()
    assert len(master) == 28
    assert ("import 2", "OR-0011", "skip", "same CaseID twice in this import") in log
    assert any(c == "OR-0029" and a == "flag" for _, c, a, _ in log) and "OR-0029" not in master


def test_reimport_keeps_surgeon_values():
    master, _, _ = scrub.run()
    scrub.sync(master, scrub.read("master-import-2.csv"))   # third run of the same export
    assert master["OR-0001"]["DurationMin"] == "75" and master["OR-0001"]["ConfirmedArrival"] == "07:00"


def test_surgeon_only_own_case_and_two_fields():
    assert result("R-03") == ("rejected", "not your case")
    assert result("R-04")[0] == "rejected"
    assert result("R-01")[0] == "applied"


def test_anesthesiologist_confirms_arrival():
    assert result("R-05") == ("applied", "ConfirmedArrival = 07:00")


def test_cancelled_is_kept_and_locked():
    master, log, _ = scrub.run()
    assert master["OR-0004"]["Status"] == "Cancelled"
    assert result("R-07") == ("rejected", "case is cancelled")


def test_reassignment_reshares():
    _, log, _ = scrub.run()
    assert any(c == "OR-0006" and a == "reassign" and "j.mensah" in d for _, c, a, d in log)
