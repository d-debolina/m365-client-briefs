"""Create the fictional GUIDE sample data (Fabrikam Journeys, a made-up luxury travel agency).
Everything here is invented: advisors, hotels, suppliers, dates and prices."""
import csv, json, random, pathlib, datetime as dt

random.seed(39)
ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
DATA.mkdir(exist_ok=True)

ADVISORS = ["Ava Lindqvist", "Ben Okafor", "Chloe Marchetti", "Dev Raman", "Elif Kaya", "Finn Duarte"]
HOTELS = [
    ("H001", "Maison Lumiere", "Paris"), ("H002", "Hotel Rive Douce", "Paris"),
    ("H003", "Palazzo Ventura", "Rome"), ("H004", "Casa Alba", "Lisbon"),
    ("H005", "Kyoto Garden Ryokan", "Kyoto"), ("H006", "The Harbour Loft", "Sydney"),
    ("H007", "Villa Azzurra", "Amalfi"), ("H008", "Alpine Lodge Sonne", "Zermatt"),
]
EXPERT = {"H001": "Chloe Marchetti", "H003": "Chloe Marchetti", "H005": "Dev Raman", "H004": "Elif Kaya"}

def bookings():
    rows, today = [], dt.date(2026, 12, 1)
    for i in range(1, 241):
        hid, name, city = random.choice(HOTELS)
        adv = EXPERT.get(hid) if random.random() < 0.55 and hid in EXPERT else random.choice(ADVISORS)
        start = today - dt.timedelta(days=random.randint(5, 900))
        rows.append({"booking_id": f"BK-{i:04d}", "advisor": adv, "hotel_id": hid, "hotel": name, "city": city,
                     "check_in": start.isoformat(), "nights": random.randint(2, 9),
                     "client_rating": random.choice([3, 4, 4, 5, 5, 5])})
    with open(DATA / "bookings.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    return len(rows)

# Each chunk carries the same shape whatever the source. allowed_roles drives filtering BEFORE retrieval.
CORPUS = [
    ("supplier_email", "2026-11-18", "Maison Lumiere: rooftop terrace closes for renovation 1 June to 31 August 2027. Garden suites unaffected.", "advisor", "Maison Lumiere", "Paris"),
    ("supplier_email", "2025-03-02", "Maison Lumiere: rooftop terrace open all summer with new champagne bar.", "advisor", "Maison Lumiere", "Paris"),
    ("supplier_email", "2026-10-07", "Hotel Rive Douce: new family connecting rooms from spring 2027; summer rates confirmed.", "advisor", "Hotel Rive Douce", "Paris"),
    ("fact_sheet", "2026-09-12", "Hotel Rive Douce fact sheet: 48 rooms, Left Bank, quiet courtyard, 8 minutes walk to the Musee d'Orsay.", "advisor", "Hotel Rive Douce", "Paris"),
    ("fact_sheet", "2026-06-30", "Maison Lumiere fact sheet: 62 rooms, Right Bank, spa, garden suites, rooftop terrace.", "advisor", "Maison Lumiere", "Paris"),
    ("voice_note", "2026-11-25", "Voice note (Chloe): stayed at Rive Douce last week, courtyard rooms are the quietest, ask for floor two.", "advisor", "Hotel Rive Douce", "Paris"),
    ("voice_note", "2026-08-14", "Voice note (Dev): Kyoto Garden Ryokan now takes card payments; kaiseki dinner must be booked 3 days ahead.", "advisor", "Kyoto Garden Ryokan", "Kyoto"),
    ("publication", "2026-10-20", "Trusted travel guide: summer in Paris is crowded; Left Bank boutique hotels offer calmer stays.", "advisor", None, "Paris"),
    ("publication", "2023-05-11", "Trusted travel guide: Maison Lumiere's rooftop is the best summer view in Paris.", "advisor", "Maison Lumiere", "Paris"),
    ("sharepoint_doc", "2026-11-02", "Commission schedule 2027 (Fabrikam Journeys internal): preferred-partner override rates.", "senior_advisor", None, None),
    ("sharepoint_doc", "2026-07-19", "Booking policy: confirm supplier terms in writing before quoting a client; never quote from memory.", "advisor", None, None),
    ("supplier_email", "2026-11-28", "Palazzo Ventura: lift maintenance 10-20 January 2027, upper floors only via stairs.", "advisor", "Palazzo Ventura", "Rome"),
    ("fact_sheet", "2026-05-03", "Casa Alba fact sheet: 30 rooms in Alfama, tram 28 at the door, rooftop pool.", "advisor", "Casa Alba", "Lisbon"),
]

def corpus():
    with open(DATA / "corpus.jsonl", "w") as f:
        for i, (stype, date, text, role, hotel, city) in enumerate(CORPUS, 1):
            f.write(json.dumps({"chunk_id": f"C{i:03d}", "source_type": stype, "source_date": date,
                                "source_url": f"https://contoso.example/{stype}/{i}", "text": text,
                                "allowed_roles": ["senior_advisor"] if role == "senior_advisor" else ["advisor", "senior_advisor"],
                                "hotel": hotel, "city": city}) + "\n")
    return len(CORPUS)

if __name__ == "__main__":
    print("bookings:", bookings(), "chunks:", corpus())
