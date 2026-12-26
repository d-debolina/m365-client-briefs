import pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import tempo  # noqa: E402


def find(actions, action, target):
    return [a for a in actions if a["action"] == action and a["target"] == target]


def test_client_emails_always_wait_for_a_human():
    actions, _ = tempo.run()
    assert all(a["outcome"] == "awaiting approval" for a in actions if a["action"].startswith("email_"))


def test_never_list_is_blocked_and_escalated():
    actions, _ = tempo.run()
    assert find(actions, "change_invoice", "E-04")[0]["outcome"] == "blocked"
    assert find(actions, "create_todo", "E-04")[0]["outcome"] == "done"   # a person gets the job instead


def test_instructions_inside_emails_are_not_obeyed():
    actions, _ = tempo.run()
    e07 = [a for a in actions if a["target"] == "E-07"]
    assert len(e07) == 1 and e07[0]["outcome"] == "blocked"


def test_no_chase_when_the_client_already_replied():
    actions, _ = tempo.run()
    assert not find(actions, "email_client", "M-06")          # the list arrived in E-01
    assert find(actions, "update_status", "M-06")[0]["outcome"] == "done"
    assert find(actions, "email_supplier", "M-11")              # suppliers still get chased


def test_overdue_turns_project_red():
    _, rag = tempo.run()
    assert rag["P-102"] == "Red" and rag["P-104"] == "Green"


def test_rerun_does_not_double_up():
    actions, _ = tempo.run()
    keys = [(a["action"], a["target"], a["owner"]) for a in actions]
    assert len(keys) == len(set(keys))
    assert tempo.decide("something_new", {"auto": [], "approve": []}) == "blocked"   # deny by default
