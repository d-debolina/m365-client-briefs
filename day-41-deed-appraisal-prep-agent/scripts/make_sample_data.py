"""Fictional data for DEED (Fabrikam Valuation Partners, a made-up commercial appraisal firm).
Counties, parcels, addresses, sources and values are invented. Nothing here is real public-record data."""
import csv, json, pathlib
D = pathlib.Path(__file__).resolve().parents[1] / "data"; D.mkdir(exist_ok=True)

def w(name, rows):
    with open(D / name, "w", newline="") as f:
        c = csv.DictWriter(f, fieldnames=list(rows[0])); c.writeheader(); c.writerows(rows)

w("assignments.csv", [
    {"assignment_id": "APR-2701", "property": "Contoso Logistics Center", "address": "100 Harbor Way, Lakeview", "county": "Lakeview County", "parcel_id": "LV-12-3345-001", "property_type": "Industrial", "due": "2027-06-04"},
    {"assignment_id": "APR-2702", "property": "Fabrikam Medical Plaza", "address": "2200 Oak Ridge Blvd, Lakeview", "county": "Lakeview County", "parcel_id": "LV-08-1102-014", "property_type": "Medical office", "due": "2027-06-08"},
    {"assignment_id": "APR-2703", "property": "Northwind Retail Strip", "address": "45 Market St, Pinecrest", "county": "Pine County", "parcel_id": "PC-0045-7781", "property_type": "Retail", "due": "2027-06-10"},
    {"assignment_id": "APR-2704", "property": "Tailspin Flex Park", "address": "8 Runway Rd, Pinecrest", "county": "Pine County", "parcel_id": "PC-0102-0020", "property_type": "Flex", "due": "2027-06-11"},
    {"assignment_id": "APR-2705", "property": "Adatum Office Tower", "address": "1 Civic Sq, Lakeview", "county": "Lakeview County", "parcel_id": "LV-01-0001-100", "property_type": "Office", "due": "2027-06-15"},
])

# How each source is reached. method: api | download | computer_use | licensed_export
w("source_registry.csv", [
    {"source_id": "CPA", "name": "County property appraiser (open-data API)", "method": "api", "priority": 1, "notes": "JSON by parcel id"},
    {"source_id": "REC", "name": "County recorder portal (deeds)", "method": "computer_use", "priority": 2, "notes": "no API; search by parcel, download deed PDF"},
    {"source_id": "GIS", "name": "County GIS zoning layer", "method": "api", "priority": 1, "notes": "zoning + flood zone by parcel"},
    {"source_id": "TAX", "name": "Tax collector bill (PDF)", "method": "download", "priority": 2, "notes": "latest bill PDF"},
    {"source_id": "CMP", "name": "Licensed comps database (export)", "method": "licensed_export", "priority": 3, "notes": "CSV export by a licensed user only; no scraping"},
])

w("field_rules.csv", [
    {"field": "owner_of_record", "type": "text", "required": "yes", "tolerance": "", "sources": "CPA|REC"},
    {"field": "site_area_acres", "type": "number", "required": "yes", "tolerance": "0.02", "sources": "CPA|GIS|REC"},
    {"field": "building_area_sf", "type": "number", "required": "yes", "tolerance": "0.01", "sources": "CPA|CMP"},
    {"field": "year_built", "type": "int", "required": "yes", "tolerance": "0", "sources": "CPA|CMP"},
    {"field": "zoning", "type": "text", "required": "yes", "tolerance": "", "sources": "GIS"},
    {"field": "flood_zone", "type": "text", "required": "yes", "tolerance": "", "sources": "GIS"},
    {"field": "last_sale_date", "type": "date", "required": "yes", "tolerance": "", "sources": "REC|CPA"},
    {"field": "last_sale_price", "type": "number", "required": "no", "tolerance": "0", "sources": "REC|CPA"},
    {"field": "assessed_value", "type": "number", "required": "yes", "tolerance": "0", "sources": "CPA|TAX"},
])

def c(a, f, v, s, ref, conf=0.95):
    return {"assignment_id": a, "field": f, "value": v, "source_id": s, "evidence": ref, "confidence": conf}

ev = lambda a, s, n: f"Evidence/{a}/{a}_{s}_{n}.pdf"
cands = []
# APR-2701: clean, sources agree
for f, v, s in [("owner_of_record", "Contoso Harbor LLC", "CPA"), ("owner_of_record", "CONTOSO HARBOR, LLC", "REC"),
                ("site_area_acres", 12.40, "CPA"), ("site_area_acres", 12.41, "GIS"), ("building_area_sf", 185000, "CPA"),
                ("year_built", 2004, "CPA"), ("zoning", "I-2 Heavy Industrial", "GIS"), ("flood_zone", "X", "GIS"),
                ("last_sale_date", "2019-03-14", "REC"), ("last_sale_price", 14250000, "REC"), ("assessed_value", 16800000, "CPA"),
                ("assessed_value", 16800000, "TAX")]:
    cands.append(c("APR-2701", f, v, s, ev("APR-2701", s, f)))
# APR-2702: building area conflict between CPA and comps export (beyond 1%)
for f, v, s in [("owner_of_record", "Fabrikam Health Properties Inc", "CPA"), ("site_area_acres", 3.10, "CPA"),
                ("building_area_sf", 42000, "CPA"), ("building_area_sf", 46500, "CMP"), ("year_built", 1998, "CPA"),
                ("zoning", "MU-2 Mixed Use", "GIS"), ("flood_zone", "AE", "GIS"), ("last_sale_date", "2015-07-01", "REC"),
                ("assessed_value", 9100000, "CPA")]:
    cands.append(c("APR-2702", f, v, s, ev("APR-2702", s, f)))
# APR-2703: zoning missing (GIS down), low-confidence OCR on sale date
for f, v, s, cf in [("owner_of_record", "Northwind Retail Partners LP", "CPA", 0.95), ("site_area_acres", 1.85, "CPA", 0.95),
                    ("building_area_sf", 18400, "CPA", 0.95), ("year_built", 1987, "CPA", 0.95), ("flood_zone", "X", "GIS", 0.95),
                    ("last_sale_date", "2011-02-30", "REC", 0.55), ("assessed_value", 3350000, "TAX", 0.92)]:
    cands.append(c("APR-2703", f, v, s, ev("APR-2703", s, f), cf))
# APR-2704: year built disagrees
for f, v, s in [("owner_of_record", "Tailspin Holdings LLC", "CPA"), ("site_area_acres", 6.00, "CPA"), ("site_area_acres", 6.05, "GIS"),
                ("building_area_sf", 61000, "CPA"), ("year_built", 2008, "CPA"), ("year_built", 2010, "CMP"),
                ("zoning", "PD Planned Development", "GIS"), ("flood_zone", "X", "GIS"), ("last_sale_date", "2021-09-30", "REC"),
                ("last_sale_price", 7400000, "REC"), ("assessed_value", 6900000, "CPA")]:
    cands.append(c("APR-2704", f, v, s, ev("APR-2704", s, f)))
# APR-2705: assessed value differs between appraiser and tax bill (different tax years)
for f, v, s in [("owner_of_record", "Adatum Civic Tower Owner LLC", "CPA"), ("site_area_acres", 0.92, "CPA"),
                ("building_area_sf", 310000, "CPA"), ("year_built", 1979, "CPA"), ("zoning", "CBD Central Business", "GIS"),
                ("flood_zone", "X", "GIS"), ("last_sale_date", "2008-12-01", "CPA"), ("assessed_value", 41000000, "CPA"),
                ("assessed_value", 39500000, "TAX")]:
    cands.append(c("APR-2705", f, v, s, ev("APR-2705", s, f)))
(D / "candidates.json").write_text(json.dumps(cands, indent=1))
print(f"wrote {len(cands)} candidate values for 5 assignments")
