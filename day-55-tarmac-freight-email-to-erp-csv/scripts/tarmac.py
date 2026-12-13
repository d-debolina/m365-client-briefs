"""TARMAC – Trigger, Archive, Read, Map, Append, CSV.

Offline twin of the Power Automate flow in the Day 55 post. It parses booking-confirmation
emails with the SAME "text between a label and the end of the line" logic the flow uses
(split / trim / formatDateTime, no AI), maps IATA codes to UN/LOCODEs, validates every row,
skips duplicates by MAWB, and writes the ERP bulk-upload CSV plus an exceptions list.

Usage:
    python scripts/tarmac.py run            # parse data/emails -> out/
    python scripts/tarmac.py expressions    # print the flow expressions per field
Standard library only. All data is fictional.
"""
import csv, re, sys, pathlib
from datetime import datetime

ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA, OUT = ROOT / "data", ROOT / "out"

# label in the email -> ERP column. One map serves both senders; only the line "shape" differs.
FIELDS = {
    "MAWB No": "MAWB_NO", "HAWB No": "HAWB_NO", "Carrier": "CARRIER_CODE", "Flight": "FLIGHT_NO",
    "Origin": "ORIGIN", "Destination": "DESTINATION", "ETD": "ETD", "ETA": "ETA", "Pieces": "PIECES",
    "Gross Weight (kg)": "GROSS_WT_KG", "Chargeable Weight (kg)": "CHARGE_WT_KG",
    "Volume (cbm)": "VOLUME_CBM", "Commodity": "COMMODITY", "Customer Reference": "CLIENT_REF",
    "Incoterm": "INCOTERM", "Currency": "CURRENCY", "Rate per kg": "BUY_RATE",
}
# How each layout writes "label -> value". These are the only per-sender differences.
LAYOUTS = {
    "colon": {"start": "{label}: ", "end": "\n"},       # MAWB No: 176-40215534
    "pipe":  {"start": "| {label} | ", "end": " |"},    # | MAWB No | 176-40215534 |
}
# Date formats per sender (formatDateTime can't parse these directly; the flow rebuilds ISO first)
DATE_IN = {"colon": "%d %b %Y %H:%M", "pipe": "%d-%m-%Y %H:%M"}


def load_csv(name):
    with open(DATA / name, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def between(text, start, end):
    """Flow equivalent: trim(first(split(coalesce(first(skip(split(body, start), 1)), ''), end)))
    Text after the FIRST occurrence of the label; '' (not an error) when the label is missing.
    first(skip(...)) is used instead of [1] because flow expressions evaluate every argument."""
    if start not in text:
        return ""
    return text.split(start, 1)[1].split(end, 1)[0].strip()


def parse_email(path, senders):
    raw = path.read_text(encoding="utf-8")
    head, body = raw.split("\n\n", 1)
    meta = dict(line.split(": ", 1) for line in head.splitlines() if ": " in line)
    domain = meta["From"].split("@", 1)[1]
    sender = next((s for s in senders if s["sender_domain"] == domain), None)
    if not sender:
        return None, meta, f"unknown sender {domain}"
    lay = LAYOUTS[sender["layout"]]
    vals = {col: between(body, lay["start"].format(label=lbl), lay["end"]) for lbl, col in FIELDS.items()}
    vals["_layout"], vals["_platform"] = sender["layout"], sender["platform"]
    return vals, meta, ""


def awb_ok(mawb):
    """IATA air waybill: 3-digit prefix, 7-digit serial + check digit = serial mod 7."""
    m = re.fullmatch(r"(\d{3})-(\d{7})(\d)", mawb or "")
    return bool(m) and int(m.group(2)) % 7 == int(m.group(3))


def num(s, places):
    s = (s or "").replace(",", "")
    return f"{float(s):.{places}f}" if re.fullmatch(r"\d+(\.\d+)?", s) else ""


def ddmmmyy(s, layout):
    try:
        return datetime.strptime(s, DATE_IN[layout]).strftime("%d-%b-%y").upper()
    except ValueError:
        return ""


def build_row(v, meta, locode, clients, cols):
    errors, row = [], {c: "" for c in cols}
    row["JOB_DATE"] = datetime.strptime(meta["Received"], "%Y-%m-%dT%H:%M:%SZ").strftime("%d-%b-%y").upper()
    for c in ("MAWB_NO", "HAWB_NO", "CARRIER_CODE", "FLIGHT_NO", "COMMODITY", "CLIENT_REF", "INCOTERM", "CURRENCY"):
        row[c] = v.get(c, "")
    if not awb_ok(row["MAWB_NO"]):
        errors.append(f"MAWB '{row['MAWB_NO']}' fails the mod-7 check digit")
    for c in ("ORIGIN", "DESTINATION"):
        code = v.get(c, "").upper()
        row[c] = locode.get(code, "")
        if not row[c]:
            errors.append(f"{c} '{code}' not in the IATA->LOCODE table (never guess: add it, then re-run)")
    row["JOB_TYPE"] = "AIR-EXP" if row["ORIGIN"].startswith("IN") else "AIR-IMP"
    for c in ("ETD", "ETA"):
        row[c] = ddmmmyy(v.get(c, ""), v["_layout"])
        if not row[c]:
            errors.append(f"{c} '{v.get(c)}' is not a date in the expected format")
    row["PIECES"] = v.get("PIECES", "") if (v.get("PIECES", "").isdigit()) else ""
    row["GROSS_WT_KG"], row["CHARGE_WT_KG"] = num(v.get("GROSS_WT_KG"), 2), num(v.get("CHARGE_WT_KG"), 2)
    row["VOLUME_CBM"], row["BUY_RATE"] = num(v.get("VOLUME_CBM"), 3), num(v.get("BUY_RATE"), 2)
    if row["BUY_RATE"] and row["CHARGE_WT_KG"]:
        row["BUY_AMOUNT"] = f"{float(row['BUY_RATE']) * float(row['CHARGE_WT_KG']):.2f}"
    prefix = row["CLIENT_REF"].split("-")[0]
    cl = next((c for c in clients if c["client_ref_prefix"] == prefix), {})
    row["SHIPPER_CODE"], row["CONSIGNEE_CODE"] = cl.get("shipper_code", ""), cl.get("consignee_code", "")
    row["SOURCE_PLATFORM"], row["SOURCE_MSG_ID"] = v["_platform"], meta.get("Message-Id", "")
    required = [r["column"] for r in load_csv("erp_columns.csv") if r["required"] == "Y"]
    missing = [c for c in required if not row[c] and not any(c in e for e in errors)]
    if missing:
        errors.append("missing required: " + ", ".join(missing))
    return row, errors


def run():
    cols = [r["column"] for r in load_csv("erp_columns.csv")]
    assert len(cols) == 25, "ERP template must have 25 columns"
    senders, clients = load_csv("senders.csv"), load_csv("clients.csv")
    locode = {r["iata"]: r["locode"] for r in load_csv("iata_to_locode.csv")}
    good, bad, seen = [], [], set()
    for p in sorted((DATA / "emails").glob("*.txt")):
        v, meta, err = parse_email(p, senders)
        if err:
            bad.append({"file": p.name, "mawb": "", "reason": err}); continue
        row, errors = build_row(v, meta, locode, clients, cols)
        if row["MAWB_NO"] in seen:
            bad.append({"file": p.name, "mawb": row["MAWB_NO"], "reason": "duplicate MAWB: already in the upload queue, skipped"}); continue
        if errors:
            bad.append({"file": p.name, "mawb": row["MAWB_NO"], "reason": "; ".join(errors)}); continue
        seen.add(row["MAWB_NO"]); good.append(row)
    OUT.mkdir(exist_ok=True)
    with open(OUT / "erp_upload.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); w.writerows(good)
    with open(OUT / "exceptions.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["file", "mawb", "reason"]); w.writeheader(); w.writerows(bad)
    lines = ["# TARMAC run report", "", f"- Emails read: {len(good) + len(bad)}", f"- Rows ready for the ERP: {len(good)}",
             f"- Exceptions for a person: {len(bad)}", "", "| File | MAWB | Why it was held back |", "|---|---|---|"]
    lines += [f"| {b['file']} | {b['mawb']} | {b['reason']} |" for b in bad]
    (OUT / "run-report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"{len(good)} rows -> out/erp_upload.csv · {len(bad)} exceptions -> out/exceptions.csv")
    return good, bad


def expressions():
    """Print the Power Automate expression for each field, per layout (paste into Compose actions)."""
    print("# TARMAC flow expressions (generated by scripts/tarmac.py expressions)\n")
    print("Set variable Body = outputs('Html_to_text')?['body'] (Content Conversion connector, standard).")
    print("Paste one expression per field into a Compose action (or straight into the Excel row).\n")
    for lay, spec in LAYOUTS.items():
        print(f"## Layout '{lay}'\n")
        end = "decodeUriComponent('%0A')" if spec["end"] == "\n" else f"'{spec['end']}'"
        for lbl, col in FIELDS.items():
            start = spec["start"].format(label=lbl)
            print(f"{col}: trim(first(split(coalesce(first(skip(split(variables('Body'), "
                  f"'{start}'), 1)), ''), {end})))")
        print()


if __name__ == "__main__":
    {"run": run, "expressions": expressions}.get(sys.argv[1] if len(sys.argv) > 1 else "run", run)()
