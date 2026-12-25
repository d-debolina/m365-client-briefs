"""Create the fictional test emails and example prompt outputs for Day 73 ROUTE.

Everything is invented: Contoso Tours is a fictional company, customers use example.com addresses.
Run: python scripts/make_data.py
"""
import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
MAILBOX = "bookings@contosotours.example"

EMAILS = [
    # 1. New enquiry, English, from a customer
    dict(id="M01", internetMessageId="<a1f3@mail.example.com>", conversationId="CONV-100", folder="Inbox",
         **{"from": "emma.berg@example.com"}, to=MAILBOX, receivedDateTime="2027-03-02T08:14:00Z",
         subject="Group cruise for our team?",
         body="Hi! We'd like to book a harbour cruise for our team of 14 people on Friday 16 April 2027, "
              "ideally late afternoon. Could you send a proposal? Kind regards, Emma Berg, Fabrikam Design. "
              "Phone +00 600 000 101"),
    # 2. New enquiry, Dutch
    dict(id="M02", internetMessageId="<b2c7@mail.example.com>", conversationId="CONV-200", folder="Inbox",
         **{"from": "joost.devries@example.com"}, to=MAILBOX, receivedDateTime="2027-03-02T09:40:00Z",
         subject="Aanvraag fietstour",
         body="Goedemiddag, wij willen graag een fietstour boeken voor 8 personen op 3 mei 2027. "
              "Kunt u een offerte sturen? Met vriendelijke groet, Joost de Vries"),
    # 3. Proposal sent from the shared mailbox (Sent Items) for M01
    dict(id="M03", internetMessageId="<c3d1@contosotours.example>", conversationId="CONV-100", folder="Sent Items",
         **{"from": MAILBOX}, to="emma.berg@example.com", receivedDateTime="2027-03-02T13:05:00Z",
         subject="RE: Group cruise for our team?",
         body="Dear Emma, thank you for your enquiry. Please find our proposal for a 90-minute harbour cruise "
              "for 14 guests on 16 April 2027 at 17:00. Total price EUR 840.00. Best wishes, Contoso Tours"),
    # 4. Customer confirms the booking (reply in the same thread)
    dict(id="M04", internetMessageId="<d4e9@mail.example.com>", conversationId="CONV-100", folder="Inbox",
         **{"from": "emma.berg@example.com"}, to=MAILBOX, receivedDateTime="2027-03-03T07:55:00Z",
         subject="RE: RE: Group cruise for our team?",
         body="Great, we confirm the booking for 14 people on 16 April. See you then! Emma"),
    # 5. The same confirmation processed again (flow re-run / duplicate delivery)
    dict(id="M04-again", internetMessageId="<d4e9@mail.example.com>", conversationId="CONV-100", folder="Inbox",
         **{"from": "emma.berg@example.com"}, to=MAILBOX, receivedDateTime="2027-03-03T07:55:00Z",
         subject="RE: RE: Group cruise for our team?",
         body="Great, we confirm the booking for 14 people on 16 April. See you then! Emma"),
    # 6. The Dutch customer writes again in a NEW thread (no conversation match) asking about the same tour
    dict(id="M06", internetMessageId="<f6a2@mail.example.com>", conversationId="CONV-300", folder="Inbox",
         **{"from": "joost.devries@example.com"}, to=MAILBOX, receivedDateTime="2027-03-04T10:02:00Z",
         subject="Fietstour 3 mei",
         body="Hallo, nog even over de fietstour op 3 mei: we worden met 10 personen in plaats van 8. Groet, Joost"),
    # 7. Newsletter / not an enquiry
    dict(id="M07", internetMessageId="<g7b5@news.example.net>", conversationId="CONV-900", folder="Inbox",
         **{"from": "news@supplier.example.net"}, to=MAILBOX, receivedDateTime="2027-03-04T11:00:00Z",
         subject="Your monthly supplier newsletter",
         body="New boat cushions are in stock! Unsubscribe at any time."),
]

# What the prompt is instructed to return (see prompt/extract-enquiry.md). These are hand-written
# examples in the agreed JSON shape, used by the teaching model instead of calling a real model.
PROMPT_OUTPUTS = {
    "M01": {"intent": "new_enquiry", "language": "en", "customer_name": "Emma Berg", "company": "Fabrikam Design",
            "email": "emma.berg@example.com", "phone": "+00 600 000 101", "activity": "Rondvaart",
            "tour_date": "2027-04-16", "group_size": 14, "quote_amount": None, "confidence": 0.93},
    "M02": {"intent": "new_enquiry", "language": "nl", "customer_name": "Joost de Vries", "company": None,
            "email": "joost.devries@example.com", "phone": None, "activity": "Fietstour",
            "tour_date": "2027-05-03", "group_size": 8, "quote_amount": None, "confidence": 0.95},
    "M03": {"intent": "proposal_sent", "language": "en", "customer_name": "Emma Berg", "company": None,
            "email": "emma.berg@example.com", "phone": None, "activity": "Rondvaart",
            "tour_date": "2027-04-16", "group_size": 14, "quote_amount": 840.00, "confidence": 0.91},
    "M04": {"intent": "booking_confirmed", "language": "en", "customer_name": "Emma", "company": None,
            "email": "emma.berg@example.com", "phone": None, "activity": None,
            "tour_date": "2027-04-16", "group_size": 14, "quote_amount": None, "confidence": 0.9},
    "M06": {"intent": "change_request", "language": "nl", "customer_name": "Joost", "company": None,
            "email": "joost.devries@example.com", "phone": None, "activity": "Fietstour",
            "tour_date": "2027-05-03", "group_size": 10, "quote_amount": None, "confidence": 0.88},
    "M07": {"intent": "not_an_enquiry", "language": "en", "customer_name": None, "company": None,
            "email": None, "phone": None, "activity": None, "tour_date": None, "group_size": None,
            "quote_amount": None, "confidence": 0.97},
}
PROMPT_OUTPUTS["M04-again"] = PROMPT_OUTPUTS["M04"]

if __name__ == "__main__":
    for e in EMAILS:
        (ROOT / "data" / "emails" / f"{e['id']}.json").write_text(json.dumps(e, indent=2, ensure_ascii=False) + "\n")
    (ROOT / "data" / "prompt-outputs.json").write_text(json.dumps(PROMPT_OUTPUTS, indent=2, ensure_ascii=False) + "\n")
    print(f"wrote {len(EMAILS)} emails and {len(PROMPT_OUTPUTS)} prompt outputs")
