import pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "app")]
import hail

def setup():
    g, opt = hail.MockGraph(), hail.read("opt_outs.csv")
    rows = hail.resolve(hail.read("contacts.csv"), g, opt)
    return g, opt, rows, hail.build_plan(rows, (hail.DATA / "template.txt").read_text(), hail.read("vessels.csv"))

def test_resolution():
    _, _, rows, _ = setup()
    by = {r["contact_id"]: (r["channel"], r["reason"]) for r in rows}
    assert by["C01"][0] == "teams" and by["C04"][0] == "email" and by["C07"][0] == "email"
    assert by["C03"] == ("none", "opted out") and by["C08"] == ("none", "duplicate contact") and by["C13"][0] == "none"

def test_nothing_goes_without_approval():
    g, opt, _, plan = setup()
    assert hail.send(plan, g, [], opt) == [] and g.sent == []

def test_second_click_sends_nothing_and_pace_is_kept():
    g, opt, _, plan = setup()
    waits = []
    for m in plan: m["approved"] = "yes"
    log = hail.send(plan, g, [], opt, sleep=waits.append)
    assert len(log) == len(plan) and waits == [2] * (len(plan) - 1)
    assert len(hail.send(plan, g, log, opt, sleep=waits.append)) == len(plan) and len(g.sent) == len(plan)

def test_late_opt_out_is_respected():
    g, _, _, plan = setup()
    plan[0]["approved"] = "yes"
    assert hail.send(plan, g, [], [{"work_email": plan[0]["email"].upper()}]) == []

def test_page_dry_run(tmp_path):
    import app as page
    page.LOG = tmp_path / "log.csv"
    c = page.app.test_client()
    html = c.get("/").get_data(as_text=True)
    csrf, mid = re.search(r'name="csrf" value="(\w+)"', html)[1], re.search(r'name="approve" value="(\w+)"', html)[1]
    assert c.post("/send", data={"approve": mid}).status_code == 400
    assert c.post("/send", data={"approve": mid, "csrf": csrf}).status_code == 302
    assert "already sent" in c.get("/").get_data(as_text=True) and len(page.read_log()) == 1
