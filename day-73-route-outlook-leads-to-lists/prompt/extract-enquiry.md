# Prompt: `ROUTE – extract enquiry`

Create it in **Power Automate → AI hub → Prompts → Build your own prompt**. One text input called `EmailText`.
Output: **JSON** (paste the example below as the format). Model: the default **Basic** tier model is enough.

## Instructions (paste as the prompt text)

```
You read one email from the shared bookings mailbox of a tour company. The email can be in Dutch or English.
Return ONLY JSON in the format given. Do not invent values: use null when the email does not say it.

intent:
- "new_enquiry"        a customer asks about a tour, cruise, walk or group activity
- "proposal_sent"      our company sends a price or proposal to a customer
- "booking_confirmed"  the customer clearly confirms or accepts the booking
- "change_request"     the customer changes date, time or group size of an existing request
- "not_an_enquiry"     anything else (newsletters, invoices from suppliers, spam, out-of-office)

activity must be one of: "Rondvaart", "Stadswandeling", "Fietstour", "Groepsuitje", or null.
tour_date as YYYY-MM-DD. If the year is missing, use the next future date.
group_size and quote_amount as numbers. email = the customer's address, never our own mailbox.
confidence = how sure you are about intent and tour_date, from 0 to 1.

Email:
{EmailText}
```

`{EmailText}` is the input. In the flow, pass: `From:` + sender + `Subject:` + subject + body text (HTML stripped with
**Html to text**).

## JSON format example

```json
{
  "intent": "new_enquiry",
  "language": "en",
  "customer_name": "Emma Berg",
  "company": "Fabrikam Design",
  "email": "emma.berg@example.com",
  "phone": null,
  "activity": "Rondvaart",
  "tour_date": "2027-04-16",
  "group_size": 14,
  "quote_amount": null,
  "confidence": 0.93
}
```

## Test it for free first

Testing a prompt inside the prompt builder doesn't consume credits. Paste each test email from `data/emails/` and compare
with `data/prompt-outputs.json`, which shows the shape and values ROUTE expects.
