# Day 78 · TENDER – Take in the ZIP, Extract, Note each file, Draft one review, Engage a human, Request quotes

A tender ZIP lands in SharePoint. A Power Automate (or Copilot Studio agent) flow extracts it, makes sure **every**
document reaches the AI review (folders skipped, nested ZIPs opened, Word/Excel converted, long PDFs reviewed in parts),
combines the per-file JSON into **one tender-level review**, sends it to an estimator for approval, and only then drafts
one RFQ per trade. Nothing is published or sent without a human.

> All data is fictional (Fabrikam Builders, "Riverside Community Hub", `.example` subcontractors).

## What's inside
| Path | What it is |
|---|---|
| `data/tender-RCH-2027-014.zip` | A realistic tender package: PDFs, a Word scope, an Excel BoQ, a `Drawings/` folder, a 60-page spec and a nested `Addenda.zip` |
| `data/subcontractors.csv` | Six fictional subcontractors by trade |
| `prompts/per-document-review.md` | Prompt 1: one JSON review per file |
| `prompts/tender-summary.md` | Prompt 2: one tender review from all the JSON |
| `flow/flow-design.md` | The flow, step by step, with the fixes for "files don't reach the AI step" |
| `scripts/tender.py` | Teaching model: naive route vs fixed route → `out/manifest-*.csv`, `out/tender-review.json`, `out/rfq-drafts.json` |
| `tests/test_tender.py` | 6 tests |
| `scripts/make_data.py`, `scripts/diagram.py` | Regenerate the ZIP and the diagram |
| `architecture.*` | Diagram (PNG / SVG / editable DOT) |

## How to use
1. `python scripts/tender.py` → the naive flow gets 4 of 9 entries to the review; the fixed flow reviews 8 documents and
   builds 1 tender review (closing date taken from the addendum).
2. `python scripts/tender.py --approved` → 6 RFQ drafts, all "DRAFT – not sent".
3. `python -m pytest tests` → 6 passed.

Checked on Microsoft Learn on 27 Dec 2026: SharePoint **Extract folder** returns items with `Id`, `Path` and `IsFolder`
(OneDrive's **Extract archive to folder** is limited to 50 MB / 100 files; no SharePoint limit is published);
prompt document inputs take PDF/PNG/JPG (Word/Excel only with code interpreter), under 25 MB in total and fewer than
50 pages; document input isn't supported when a prompt is added as an agent tool; **Get file content** takes the Id,
**Get file content using path** takes the Path; agent flows are billed in Copilot Credits (13 per 100 actions);
multistage and AI approvals in agent flows are preview.
