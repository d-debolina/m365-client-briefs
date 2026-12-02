"""Checks the portal scope rules: which properties each portal contact can see at each of the four levels.
Mirrors Power Pages parent/child table permissions: Portfolio -> Region -> Property -> Unit."""
import csv, pathlib
D = pathlib.Path(__file__).resolve().parents[1] / "data"
props = list(csv.DictReader(open(D / "properties.csv")))
units = list(csv.DictReader(open(D / "units.csv")))

def visible_properties(level, scope):
    if level == "Portfolio": return {p["property_id"] for p in props if p["portfolio_id"] == scope}
    if level == "Region":    return {p["property_id"] for p in props if p["region_id"] == scope}
    if level == "Property":  return {scope}
    if level == "Unit":      return {u["property_id"] for u in units if u["unit_id"] == scope}
    return set()

def visible_units(level, scope):
    if level == "Unit": return {scope}
    ps = visible_properties(level, scope)
    return {u["unit_id"] for u in units if u["property_id"] in ps}

if __name__ == "__main__":
    for c in csv.DictReader(open(D / "portal_contacts.csv")):
        print(f"{c['contact']:48} {c['level']:9} -> {len(visible_properties(c['level'], c['scope_id'])):2} properties, {len(visible_units(c['level'], c['scope_id'])):2} units")
