import base64, json, pathlib, sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "api"))
from mirror_core import (SAFE_FIELDS, NotMapped, caller_upn, load_user_map, my_pending_tasks,  # noqa: E402
                         oracle_user_for, response_body)

TASKS = json.loads((ROOT / "data/oracle_tasks_mock.json").read_text(encoding="utf-8"))["items"]
USERS = load_user_map(ROOT / "data/user_map.csv")


def principal(upn):
    p = {"claims": [{"typ": "preferred_username", "val": upn}]}
    return {"x-ms-client-principal": base64.b64encode(json.dumps(p).encode()).decode()}


def test_caller_comes_from_easy_auth_header():
    assert caller_upn(principal("Omar.Saleh@fabrikam.example")) == "omar.saleh@fabrikam.example"


def test_no_header_is_rejected():
    with pytest.raises(PermissionError):
        caller_upn({})


def test_each_manager_sees_only_their_own_tasks():
    for upn, oracle_user in USERS.items():
        if not oracle_user:
            continue
        mine = my_pending_tasks(TASKS, oracle_user)
        own_numbers = {t["number"] for t in TASKS if t["assignee"] == oracle_user and t["state"] == "ASSIGNED"}
        assert {t["number"] for t in mine} == own_numbers


def test_completed_and_withdrawn_are_hidden():
    numbers = {t["number"] for t in my_pending_tasks(TASKS, "MHADDAD")}
    assert 1999 not in numbers and 1998 not in numbers


def test_only_safe_fields_leave_the_api():
    for t in my_pending_tasks(TASKS, "OSALEH"):
        assert set(t) <= set(SAFE_FIELDS)
        assert "assignee" not in t and "fromUser" not in t


def test_newest_first_and_limit():
    mine = my_pending_tasks(TASKS, "OSALEH", limit=3)
    assert len(mine) == 3
    assert [t["createdDate"] for t in mine] == sorted([t["createdDate"] for t in mine], reverse=True)


def test_user_without_oracle_account():
    with pytest.raises(NotMapped):
        oracle_user_for("sara.khalil@fabrikam.example", USERS)


def test_oracle_user_with_nothing_pending_gets_empty_list():
    assert response_body(my_pending_tasks(TASKS, "YALI"), "ar") == {"count": 0, "lang": "ar", "tasks": []}
