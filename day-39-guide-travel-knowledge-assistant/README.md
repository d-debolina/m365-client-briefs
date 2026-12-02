# Day 39 · GUIDE – Grounded, Up-to-date, Indexed, Dated Evidence

An internal knowledge assistant for travel advisors that gives **one cited, dated answer** from five
sources: booking history, a supplier mailbox, SharePoint documents, voice notes and trusted publications.
Everything sits in **one PostgreSQL store** with keyword + vector search fused by Reciprocal Rank Fusion,
inside the client's own Azure subscription. Built for a fictional agency (**Fabrikam Journeys**).

> All agencies, advisors, hotels, suppliers and dates here are fictional. Use a trial subscription.

## What's inside
| Path | What it is |
|---|---|
| `data/bookings.csv` | 240 fictional bookings (advisor × hotel × date × client rating) |
| `data/corpus.jsonl` | 13 chunks in one shape: source type, URL, **source date**, allowed roles, text |
| `scripts/make_sample_data.py` | (Re)creates the data |
| `scripts/guide.py` | Offline retrieval core: role trim → keyword + semantic stand-ins → RRF → freshness rules |
| `scripts/expert_finder.py` | "Who knows this hotel best?" with arithmetic, not an LLM |
| `scripts/evaluate.py` + `eval/eval-questions.csv` | 7-question evaluation (must cite / must not return / must flag stale) |
| `sql/schema.sql` | Azure Database for PostgreSQL: table, GIN + DiskANN indexes, the hybrid RRF query |
| `docs/answer-prompt.md` | Cite-or-refuse prompt with dates |
| `docs/source-freshness-rules.md` | How long each source type stays trustworthy |
| `tests/test_guide.py` | 6 tests incl. "advisors never see the commission schedule" |
| `architecture.*` | Diagram (PNG / SVG / editable DOT) |

## How to use
1. `python scripts/make_sample_data.py`
2. `python scripts/guide.py "Where should I book a client in Paris this summer, somewhere quiet?"`
3. `python scripts/expert_finder.py "Maison Lumiere"`
4. `python scripts/evaluate.py` and `python -m pytest tests`
5. In Azure, run `sql/schema.sql` on a flexible server with `vector` (and optionally `pg_diskann`) allow-listed.

Features, model/region availability and preview flags were checked on Microsoft Learn on 2 Dec 2026; re-check them.
