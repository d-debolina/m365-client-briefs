import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import tunnel  # noqa: E402


def dev(**kw):
    base = dict(device="X", user="u", platform="iOS", os_version="18.0", ownership="Corporate", enrolment="ADE",
                enrolled="yes", compliant="yes", last_checkin_days="1", rollout_group="GRP-PILOT")
    base.update(kw); return base


def test_ios_uses_tunnel():
    assert tunnel.vpn_path(dev())[0] == "Microsoft Tunnel"

def test_mac_and_windows_need_ikev2():
    assert tunnel.vpn_path(dev(platform="macOS", os_version="15.0"))[0].startswith("IKEv2")
    assert tunnel.vpn_path(dev(platform="Windows", os_version="11 24H2"))[0].startswith("IKEv2")

def test_android_dedicated_and_android10_have_no_tunnel():
    assert tunnel.vpn_path(dev(platform="Android", os_version="13", enrolment="Dedicated"))[0] == "none"
    assert tunnel.vpn_path(dev(platform="Android", os_version="10", enrolment="FullyManaged"))[0] == "none"

def test_blockers():
    assert tunnel.blockers(dev()) == []
    assert "not enrolled in Intune" in tunnel.blockers(dev(enrolled="no", compliant="no", last_checkin_days=""))
    assert any("below minimum" in b for b in tunnel.blockers(dev(os_version="16.7")))
    assert any("no check-in" in b for b in tunnel.blockers(dev(last_checkin_days="9")))

def test_break_glass_excluded_in_every_policy():
    for f in (ROOT / "policies").glob("CA*.json"):
        p = json.loads(f.read_text())
        assert "{{GRP-CA-BREAKGLASS}}" in p["conditions"]["users"]["excludeGroups"], f.name
        assert p["state"] == "enabledForReportingButNotEnforced", f.name

def test_lockout_finds_six_users_and_skips_break_glass():
    tunnel.OUT.mkdir(exist_ok=True)
    lost, partial = tunnel.lockout()
    names = [u for u, _ in lost]
    assert len(lost) == 6 and "alex.morgan" not in names and not any(n.startswith("bg-") for n in names)

def test_plan_marks_pilot_no_go_while_a_device_is_blocked():
    text = "\n".join(tunnel.plan())
    assert "GRP-PILOT" in text and "NO-GO" in text
