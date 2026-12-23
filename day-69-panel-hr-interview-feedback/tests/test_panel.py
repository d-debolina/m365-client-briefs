import pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import panel  # noqa: E402


def test_ladder():
    assert panel.step_due(5) is None
    assert panel.step_due(24).startswith("reminder 1")
    assert panel.step_due(50).startswith("reminder 2")
    assert panel.step_due(80).startswith("escalate")

def test_nobody_who_replied_is_nudged():
    interviews, feedback = panel.load()
    rows = panel.nudges(interviews, feedback, panel.ts("2027-03-03T12:00"))
    replied = {(r["interview_id"], r["interviewer"]) for r in feedback}
    assert rows and all((r[0], r[2]) not in replied for r in rows)

def test_too_early_means_no_nudge():
    interviews, feedback = panel.load()
    rows = panel.nudges(interviews, feedback, panel.ts("2027-03-01T12:00"))
    assert rows == []

def test_only_complete_panels_are_summarised():
    interviews, feedback = panel.load()
    done, waiting = panel.consolidate(interviews, feedback)
    assert set(done) == {"INT-1001", "INT-1003"}
    assert waiting["INT-2001"] == ["marcus.boyd"]

def test_split_panel_is_flagged():
    rows = [dict(interviewer="a", technical="5", communication="4", culture_add="4", recommendation="Hire", notes=""),
            dict(interviewer="b", technical="2", communication="4", culture_add="4", recommendation="No hire", notes="")]
    s = panel.summarise({"candidate": "X", "role": "R", "stage": "S", "hiring_manager": "m"}, rows)
    assert any("technical" in f for f in s["flags"]) and any("split" in f for f in s["flags"])
