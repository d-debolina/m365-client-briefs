import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))
import tarmac


def test_check_digit():
    assert tarmac.awb_ok("176-40215534")
    assert not tarmac.awb_ok("784-55501238")
    assert not tarmac.awb_ok("17640215534")


def test_between_matches_flow_logic():
    body = "MAWB No: 176-40215534\nCarrier: EK\n"
    assert tarmac.between(body, "Carrier: ", "\n") == "EK"
    assert tarmac.between(body, "Flight: ", "\n") == ""


def test_dates_and_numbers():
    assert tarmac.ddmmmyy("03 Mar 2027 04:25", "colon") == "03-MAR-27"
    assert tarmac.ddmmmyy("04-03-2027 02:55", "pipe") == "04-MAR-27"
    assert tarmac.num("1,204.00", 2) == "1204.00"


def test_run_holds_back_bad_rows():
    good, bad = tarmac.run()
    assert len(good) == 3 and len(bad) == 3
    reasons = " ".join(b["reason"] for b in bad)
    assert "check digit" in reasons and "LOCODE" in reasons and "duplicate" in reasons
    assert all(len(r) == 25 for r in good)
