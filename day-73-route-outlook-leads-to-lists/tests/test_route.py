import pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import route  # noqa: E402


def run():
    emails, outputs = route.load()
    return route.process(emails, outputs)


def test_two_leads_from_two_customers():
    leads, _ = run()
    assert [l["E-mail"] for l in leads] == ["emma.berg@example.com", "joost.devries@example.com"]


def test_journey_new_proposal_confirmed():
    leads, _ = run()
    emma = leads[0]
    assert emma["Status"] == "Bevestigd" and emma["Offertebedrag"] == 840.0


def test_reprocessing_the_same_email_does_nothing():
    leads, log = run()
    assert ("M04-again", "skipped", "already processed (same Internet Message ID)") in log
    assert len(leads) == 2


def test_new_thread_matches_on_email_and_date():
    leads, _ = run()
    joost = leads[1]
    assert joost["AantalPersonen"] == 10 and set(joost["GesprekIds"]) == {"CONV-200", "CONV-300"}


def test_status_never_moves_backwards():
    lead = {"Status": "Bevestigd"}
    assert route.advance(lead, "Offerte verstuurd") is False and lead["Status"] == "Bevestigd"


def test_newsletter_is_ignored():
    _, log = run()
    assert ("M07", "ignored", "not an enquiry") in log
