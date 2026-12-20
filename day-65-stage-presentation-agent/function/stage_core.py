"""STAGE core: validate a slide plan, check it against its sources, build a branded .pptx and check the brand.

Used by the Azure Function (function_app.py) and by scripts/run_demo.py.
Needs: python-pptx. Everything else is standard library.
"""
from __future__ import annotations

import io
import re
from urllib.parse import urlparse

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.util import Inches, Pt

WIDE = (Inches(13.333), Inches(7.5))


# ---------- 1. Plan validation ----------
def source_kind(url: str, rules: dict) -> str:
    """'internal' for the tenant's SharePoint / Confluence, 'blocked' for banned sites, else 'external'."""
    host = (urlparse(url).hostname or "").lower()
    if any(host == d or host.endswith("." + d) for d in rules["allowed_internal_domains"]):
        return "internal"
    if any(host == d or host.endswith("." + d) for d in rules.get("blocked_external_domains", [])):
        return "blocked"
    return "external"


def validate_plan(plan: dict, rules: dict) -> list[dict]:
    """Return a list of issues. Severity 'error' stops the build, 'warning' goes into the quality report."""
    issues = []
    if plan.get("template") not in rules["templates"]:
        issues.append({"slide": 0, "severity": "error", "rule": "template",
                       "detail": f"Unknown template '{plan.get('template')}'. Use one of {sorted(rules['templates'])}."})
    for i, s in enumerate(plan.get("slides", []), start=1):
        if not s.get("sources"):
            issues.append({"slide": i, "severity": "error", "rule": "no-source",
                           "detail": "Slide has no source. STAGE does not ship uncited content."})
        if len(s.get("bullets", [])) > rules["max_bullets"]:
            issues.append({"slide": i, "severity": "warning", "rule": "too-many-bullets",
                           "detail": f"{len(s['bullets'])} bullets (max {rules['max_bullets']})."})
        for b in s.get("bullets", []):
            if len(b.split()) > rules["max_words_per_bullet"]:
                issues.append({"slide": i, "severity": "warning", "rule": "long-bullet",
                               "detail": f"'{b[:40]}...' has {len(b.split())} words (max {rules['max_words_per_bullet']})."})
        for src in s.get("sources", []):
            kind = source_kind(src["url"], rules)
            if kind == "blocked":
                issues.append({"slide": i, "severity": "error", "rule": "blocked-source",
                               "detail": f"{src['url']} is on the blocked list."})
    return issues


# ---------- 2. Similarity check (is it copied?) ----------
def _shingles(text: str, n: int = 5) -> set[str]:
    words = re.findall(r"[a-z0-9]+", text.lower())
    return {" ".join(words[i:i + n]) for i in range(max(0, len(words) - n + 1))}


def similarity_check(plan: dict, source_texts: dict[str, str], threshold: float = 0.6, min_words: int = 11) -> list[dict]:
    """Flag bullets that copy long runs of words from a source.

    Simple 5-word shingle overlap. It is a guard rail for internal re-use, not a plagiarism service:
    it can't see the whole web. Copied text isn't removed, it's flagged so the presenter can quote and attribute it.
    Short factual bullets (under min_words) are expected to match their source and are skipped.
    """
    flags = []
    for i, s in enumerate(plan.get("slides", []), start=1):
        for b in s.get("bullets", []):
            if len(b.split()) < min_words:
                continue
            sh = _shingles(b)
            if not sh:
                continue
            for name, text in source_texts.items():
                overlap = len(sh & _shingles(text)) / len(sh)
                if overlap >= threshold:
                    flags.append({"slide": i, "bullet": b, "source": name, "overlap": round(overlap, 2)})
    return flags


# ---------- 3. Build the deck ----------
def _rgb(hex_: str) -> RGBColor:
    return RGBColor.from_string(hex_)


def _style(run, font: str, size: int, colour: str, bold: bool = False):
    run.font.name, run.font.size, run.font.bold = font, Pt(size), bold
    run.font.color.rgb = _rgb(colour)


def _band(slide, rules, tpl, height=Inches(1.25)):
    c = rules["colours"]
    band = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, WIDE[0], height)
    band.fill.solid(); band.fill.fore_color.rgb = _rgb(c[tpl["title_band"]]); band.line.fill.background()
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, height, WIDE[0], Inches(0.08))
    bar.fill.solid(); bar.fill.fore_color.rgb = _rgb(c[tpl["accent_bar"]]); bar.line.fill.background()


def _title(slide, text, rules, top=Inches(0.25), size=32, colour="FFFFFF"):
    tb = slide.shapes.add_textbox(Inches(0.6), top, Inches(12), Inches(0.9))
    tb.name = "STAGE Title"
    r = tb.text_frame.paragraphs[0].add_run(); r.text = text
    _style(r, rules["fonts"]["title"], size, colour, bold=True)


def build_deck(plan: dict, rules: dict, images: dict[int, bytes] | None = None) -> bytes:
    """Return the .pptx as bytes. images = {slide_number: png_bytes} (optional, e.g. from an image model)."""
    images = images or {}
    tpl = rules["templates"][plan["template"]]
    c, f = rules["colours"], rules["fonts"]
    prs = Presentation()
    prs.slide_width, prs.slide_height = WIDE
    blank = prs.slide_layouts[6]

    # Title slide
    s = prs.slides.add_slide(blank)
    _band(s, rules, tpl, height=Inches(4.2))
    _title(s, plan["title"], rules, top=Inches(1.6), size=40)
    sub = s.shapes.add_textbox(Inches(0.6), Inches(2.7), Inches(12), Inches(0.8))
    r = sub.text_frame.paragraphs[0].add_run(); r.text = plan.get("subtitle", "")
    _style(r, f["body"], 20, "FFFFFF")

    all_sources = []
    for n, sl in enumerate(plan["slides"], start=1):
        s = prs.slides.add_slide(blank)
        _band(s, rules, tpl)
        _title(s, sl["title"], rules)
        width = Inches(7.4) if n in images else Inches(12)
        body = s.shapes.add_textbox(Inches(0.6), Inches(1.7), width, Inches(4.8))
        body.name = "STAGE Body"
        tf = body.text_frame; tf.word_wrap = True
        for k, b in enumerate(sl["bullets"]):
            p = tf.paragraphs[0] if k == 0 else tf.add_paragraph()
            r = p.add_run(); r.text = "• " + b
            _style(r, f["body"], 22, c["text"])
            p.space_after = Pt(10)
        if n in images:
            s.shapes.add_picture(io.BytesIO(images[n]), Inches(8.4), Inches(1.8), width=Inches(4.4))
        # Footer citation markers, full list on the Sources slide
        refs = []
        for src in sl["sources"]:
            if src["url"] not in [a["url"] for a in all_sources]:
                all_sources.append({**src, "kind": source_kind(src["url"], rules)})
            refs.append(str([a["url"] for a in all_sources].index(src["url"]) + 1))
        foot = s.shapes.add_textbox(Inches(0.6), Inches(6.85), Inches(12), Inches(0.4))
        r = foot.text_frame.paragraphs[0].add_run(); r.text = "Sources: [" + "], [".join(refs) + "]"
        _style(r, f["body"], 11, c["text"])
        # Speaker notes keep the full citations for the presenter
        s.notes_slide.notes_text_frame.text = "\n".join(
            f"[{refs[j]}] {src['title']} ({source_kind(src['url'], rules)}): {src['url']}" for j, src in enumerate(sl["sources"]))

    # Sources slide, internal and external kept apart (brand rule)
    s = prs.slides.add_slide(blank)
    _band(s, rules, tpl)
    _title(s, "Sources", rules)
    tb = s.shapes.add_textbox(Inches(0.6), Inches(1.7), Inches(12), Inches(5))
    tf = tb.text_frame; tf.word_wrap = True
    first = True
    for kind, label in (("internal", "Internal"), ("external", "External")):
        for idx, src in enumerate(all_sources, start=1):
            if src["kind"] != kind:
                continue
            p = tf.paragraphs[0] if first else tf.add_paragraph(); first = False
            r = p.add_run(); r.text = f"[{idx}] {label}: {src['title']} – {src['url']}"
            _style(r, f["body"], 14, c["text"])
    return _save(prs)


def _save(prs) -> bytes:
    buf = io.BytesIO(); prs.save(buf); return buf.getvalue()


# ---------- 4. Brand check on the finished file ----------
def brand_check(pptx_bytes: bytes, rules: dict) -> list[str]:
    """Open the generated deck and check fonts and colours against the brand rules."""
    allowed_fonts = set(rules["fonts"].values())
    allowed_colours = {v.upper() for v in rules["colours"].values()}
    problems = []
    prs = Presentation(io.BytesIO(pptx_bytes))
    for n, slide in enumerate(prs.slides, start=1):
        for shape in slide.shapes:
            if not shape.has_text_frame:
                continue
            for p in shape.text_frame.paragraphs:
                for r in p.runs:
                    if r.font.name and r.font.name not in allowed_fonts:
                        problems.append(f"Slide {n}: font '{r.font.name}' is not a brand font")
                    try:
                        col = str(r.font.color.rgb).upper()
                    except AttributeError:
                        col = None
                    if col and col not in allowed_colours:
                        problems.append(f"Slide {n}: colour #{col} is not a brand colour")
    return problems
