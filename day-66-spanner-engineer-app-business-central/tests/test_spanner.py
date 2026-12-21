import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))
import spanner as s

ALLOC, SUBS = s.read("allocations.csv"), s.read("submissions.csv")

def test_sync_is_idempotent():
    store, first = s.sync_lines(s.read("bc_service_lines.csv"), s.read("dv_service_lines.csv"))
    assert (len(first["created"]), len(first["updated"]), len(first["rejected"])) == (2, 1, 1)
    _, again = s.sync_lines(s.read("bc_service_lines.csv"), store.values())
    assert not again["created"] and not again["updated"]

def test_order_waits_for_every_allocation():
    st = s.order_status(ALLOC)
    assert st["SO-1001"] == "Ready to complete" and st["SO-1002"] == "1 of 2 submitted"
    assert s.order_status(ALLOC, {"A-06"})["SO-1003"] == "0 of 1 submitted"

def test_overlap_found():
    assert s.overlaps(ALLOC) == [("Alex", "A-01", "A-03")]

def test_each_submission_posts_once():
    post, skipped, held = s.plan_postings(SUBS, ALLOC)
    ids = [p["submission_id"] for p in post]
    assert len(ids) == len(set(ids)) == 4 and len(skipped) == 1 and len(held) == 2

def test_reconcile_and_environments():
    post, _, _ = s.plan_postings(SUBS, ALLOC)
    assert dict(s.reconcile(post, s.read("bc_posted.csv"))) == {
        "s-0001": "posted 2 times", "s-0003": "missing in Business Central", "s-0004": "hours or stock differ"}
    env = s.compare_environments(json.loads((s.DATA / "environments.json").read_text()))
    assert len(env) == 6 and sum(sev == "High" for sev, _ in env) == 4
