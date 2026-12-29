import pathlib, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))
import phase  # noqa: E402


def test_sample_plan_has_no_problems_and_fits_6_and_12_weeks():
    problems, ess_end, full_end = phase.check_plan(phase.load_plan())
    assert problems == []
    assert ess_end <= 6 and full_end <= 12


def test_task_starting_before_dependency_ends_is_flagged():
    plan = phase.load_plan()
    plan["I03"]["start_week"] = 2  # switch CA On before MFA registration finishes
    problems, _, _ = phase.check_plan(plan)
    assert any(p.startswith("I03 starts in week 2") for p in problems)


def test_essential_task_cannot_depend_on_optional_one():
    plan = phase.load_plan()
    plan["H03"]["deps"].append("C03")
    problems, _, _ = phase.check_plan(plan)
    assert any("depends on non-essential C03" in p for p in problems)


def test_conditional_access_must_exclude_break_glass_and_start_report_only():
    bad = [{"name": "X", "state": "enabled", "exclude": []}]
    problems = phase.check_conditional_access(bad)
    assert len(problems) == 2


def test_dlp_needs_simulation_first():
    bad = [{"policy": "Y", "stages": [{"mode": "block", "days": 0}]}]
    assert phase.check_dlp(bad)


def test_backup_cost_counts_recycle_bin_too():
    scope = [{"size_gib": "1", "second_stage_recycle_gib": "1", "critical": "Yes"},
             {"size_gib": "2", "second_stage_recycle_gib": "0", "critical": "No"}]
    assert phase.backup_cost(scope) == (4.0, 0.6)
    assert phase.backup_cost(scope, critical_only=True) == (2.0, 0.3)
