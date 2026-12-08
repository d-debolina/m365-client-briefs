import pathlib, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))
import remind  # noqa: E402

C, T, L = remind.read("clients.csv"), remind.read("templates.csv"), remind.read("send_log.csv")


def test_validator_finds_the_planted_problems():
    problems = " ".join(p for _, p in remind.validate(C, T))
    for text in ["invalid or missing To", "commas", "no active template", "duplicate row"]:
        assert text in problems


def test_already_sent_keys_are_skipped():
    batch, stats = remind.plan(C, T, L, "2027-02")
    assert stats["skipped"]["already sent"] == 3
    assert len({b["RunKey"] for b in batch}) == len(batch)


def test_rerun_after_full_send_sends_nothing():
    batch, _ = remind.plan(C, T, L, "2027-02")
    log = L + [{"RunKey": b["RunKey"], "Status": "Sent"} for b in batch]
    again, _ = remind.plan(C, T, log, "2027-02")
    assert again == []


def test_quarterly_only_in_quarter_months():
    feb, _ = remind.plan(C, T, L, "2027-02")
    apr, _ = remind.plan(C, T, L, "2027-04")
    assert not any("-BAS-" in b["RunKey"] for b in feb)
    assert any("-BAS-" in b["RunKey"] for b in apr)


def test_test_mode_sends_only_to_test_address():
    batch, stats = remind.plan(C, T, L, "2027-02", test_to="test@contoso.example")
    assert stats["test_mode"] and all(b["To"] == "test@contoso.example" and not b["Cc"] for b in batch)


def test_placeholders_are_all_filled_and_limits_hold():
    batch, stats = remind.plan(C, T, L, "2027-02")
    assert all("{{" not in b["Subject"] + b["BodyHtml"] for b in batch)
    assert stats["recipient_limit_ok"] and stats["action_limit_ok"]
