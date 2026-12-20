"""Run STAGE offline on the sample plan: validate, similarity check, build the deck, brand check, write a report.

Run from the day folder:  python scripts/run_demo.py
Outputs: out/STAGE-demo-deck.pptx and out/quality-report.md
"""
import json, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "function"))
from stage_core import validate_plan, similarity_check, build_deck, brand_check, source_kind  # noqa: E402

rules = json.loads((ROOT / "data/brand_rules.json").read_text())
plan = json.loads((ROOT / "data/slide_plan_sample.json").read_text())
sources = {p.name: p.read_text() for d in ("knowledge", "confluence") for p in sorted((ROOT / "data" / d).glob("*.md"))}

issues = validate_plan(plan, rules)
errors = [i for i in issues if i["severity"] == "error"]
flags = similarity_check(plan, sources)
lines = ["# STAGE quality report", "", f"Deck: **{plan['title']}** · template `{plan['template']}` · {len(plan['slides'])} content slides", ""]

if errors:
    lines += ["## Build stopped", ""] + [f"- Slide {e['slide']}: {e['detail']}" for e in errors]
else:
    deck = build_deck(plan, rules)
    (ROOT / "out/STAGE-demo-deck.pptx").write_bytes(deck)
    brand = brand_check(deck, rules)
    lines += ["## Built", "", "`out/STAGE-demo-deck.pptx` (title slide, content slides, Sources slide)", ""]
    lines += ["## Brand check", ""] + ([f"- {b}" for b in brand] or ["- All fonts and colours match the brand rules"]) + [""]

lines += ["## Plan warnings", ""] + ([f"- Slide {i['slide']} ({i['rule']}): {i['detail']}" for i in issues if i["severity"] == "warning"] or ["- None"]) + [""]
lines += ["## Possible copied text (quote and attribute, or rewrite)", ""]
lines += [f"- Slide {f['slide']}: \"{f['bullet']}\" matches {f['source']} ({int(f['overlap']*100)}% of 5-word runs)" for f in flags] or ["- None"]
ext = sorted({s["url"] for sl in plan["slides"] for s in sl["sources"] if source_kind(s["url"], rules) == "external"})
lines += ["", "## External sources (labelled External on the Sources slide)", ""] + ([f"- {u}" for u in ext] or ["- None"])

(ROOT / "out/quality-report.md").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
