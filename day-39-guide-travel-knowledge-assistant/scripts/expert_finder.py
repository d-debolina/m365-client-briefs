"""'Who on the team knows this hotel best?' answered with arithmetic, not an LLM.
Score = bookings in the last 24 months (weighted by recency) x average client rating."""
import csv, pathlib, datetime as dt
from collections import defaultdict
ROOT = pathlib.Path(__file__).resolve().parents[1]
TODAY = dt.date(2026, 12, 1)

def experts(hotel, top=3):
    s, n, r = defaultdict(float), defaultdict(int), defaultdict(list)
    for b in csv.DictReader(open(ROOT / "data" / "bookings.csv")):
        if b["hotel"].lower() != hotel.lower():
            continue
        age = (TODAY - dt.date.fromisoformat(b["check_in"])).days
        if age > 730:
            continue
        s[b["advisor"]] += 1.0 if age <= 365 else 0.5
        n[b["advisor"]] += 1; r[b["advisor"]].append(int(b["client_rating"]))
    ranked = sorted(s, key=lambda a: -(s[a] * (sum(r[a]) / len(r[a]))))
    return [(a, n[a], round(sum(r[a]) / len(r[a]), 1)) for a in ranked[:top]]

if __name__ == "__main__":
    import sys
    h = " ".join(sys.argv[1:]) or "Maison Lumiere"
    for a, cnt, avg in experts(h):
        print(f"{a}: {cnt} bookings in 24 months, avg client rating {avg}")
