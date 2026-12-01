# Day 37 · CLERK – Classify, Label, Extract, Route, Keep

A Copilot Studio + SharePoint pattern that reads each new document, fills its metadata with AI, asks a person
in Teams only for the fields it couldn't find, and then files the document in the right library with a log entry.
Built for a fictional company (**Contoso Ltd**) and its fictional suppliers.

> All companies, people, invoices and amounts here are fictional. Use a trial tenant.

## What's inside
| Path | What it is |
|---|---|
| `data/routing-rules.csv` | Document type → destination library + required columns (import as a Microsoft List) |
| `data/intake-documents.json` | 12 fictional documents with the metadata an AI step returned (gaps and a duplicate on purpose) |
| `scripts/make_sample_data.py` | (Re)creates the two data files |
| `scripts/route.py` | The routing check the flow uses: Ready / Needs info / Needs review / Duplicate → `out/filing-plan.csv` |
| `tests/test_clerk.py` | 5 tests for the routing rules |
| `docs/extraction-prompt.md` | Prompt + JSON schema for the *Run a prompt* node ("null if unsure") |
| `docs/agent-instructions.md` | CLERK agent instructions and its two tools |
| `docs/library-setup.md` | Columns, libraries, lists and the three flows |
| `architecture.*` | Diagram (PNG / SVG / editable DOT) |

## How to use
1. `python scripts/make_sample_data.py`
2. `python scripts/route.py` → `out/filing-plan.csv` (6 Ready, 4 Needs info, 1 Needs review, 1 Duplicate)
3. `python -m pytest tests`
4. Build the site from `docs/library-setup.md`. Features, preview status and prices were checked on
   Microsoft Learn and Microsoft's pricing pages on 1 Dec 2026; re-check them before you build or quote.
