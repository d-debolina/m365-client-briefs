import sys, pathlib, subprocess

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
subprocess.run([sys.executable, str(ROOT / "scripts" / "make_sample_data.py")], check=True, capture_output=True)

import gate_check as gc  # noqa: E402
import char_budget as cb  # noqa: E402


def rows_for(gate_id="G2"):
    playbook, state, status, evidence = gc.load()
    _, rows = gc.check_gate(gate_id, playbook, status, evidence)
    return {r["criterion"]: r for r in rows}


def test_sounds_good_is_not_approval():
    r = rows_for()["G2-C3"]
    assert r["result"] == gc.UNVERIFIED
    assert r["evidence"] == "E3"
    assert r["play"] == "P-G2-2"


def test_explicit_email_is_approval_even_after_spoken_yes():
    r = rows_for()["G2-C4"]
    assert r["result"] == gc.MET and r["evidence"] == "E5" and r["play"] is None


def test_blocking_questions_not_met():
    assert rows_for()["G2-C2"]["result"] == gc.NOT_MET


def test_published_file_met():
    assert rows_for()["G2-C1"]["result"] == gc.MET


def test_g1_passed():
    assert all(r["result"] == gc.MET for r in rows_for("G1").values())


def test_no_approver_message_is_not_met():
    assert rows_for("G3")["G3-C2"]["result"] == gc.NOT_MET


def test_every_open_criterion_has_a_play_from_the_playbook():
    playbook, *_ = gc.load()
    play_ids = {p["id"] for g in playbook["gates"] for p in g["plays"]}
    for r in rows_for().values():
        if r["result"] != gc.MET:
            assert r["play"] in play_ids


def test_prompts_within_budget():
    rows, ok = cb.check()
    assert ok, rows
