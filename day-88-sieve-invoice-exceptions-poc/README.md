# Day 88 · SIEVE – Scan, Identify, Evaluate, Verify, Escalate

A finance team wants a small proof of concept on Dynamics 365 / Dataverse, Power Automate and AI: read
supplier invoices, check them against reference lists, and send the exceptions to a person for review.
SIEVE uses the AI Builder prebuilt invoice model to read each PDF, plain deterministic rules to check it,
Dataverse to keep the result, and a Teams card plus a small model-driven app for the reviewer.

> All data is fictional (Contoso / Fabrikam-style suppliers, invented tax ids and numbers). The PDFs say
> "fictional sample invoice" on the page.

## What's inside
| Path | What it is |
|---|---|
| `data/invoices/INV-01.pdf` … `INV-12.pdf` | 12 sample invoices: 2 clean, 10 with one planted problem each (one has two) |
| `data/invoices-extracted.json` | What the invoice model returns for each PDF (fields + confidence), so you can test without AI |
| `data/suppliers.csv`, `data/purchase_orders.csv`, `data/tax_rates.csv` | Reference lists |
| `data/rules.json` | 2% amount tolerance, 0.8 minimum confidence, fields to check |
| `data/expected-exceptions.json` | The answer key, one list of codes per invoice |
| `scripts/sieve_check.py` | The checks → `out/results.csv`, `out/exceptions.md` |
| `docs/build-guide.md` | Tables, the flow step by step, review app, optional prompt |
| `tests/test_sieve.py` | 5 tests |
| `scripts/make_data.py`, `scripts/diagram.py` | Regenerate the data, PDFs and diagram |
| `architecture.*` | Diagram (PNG / SVG / editable DOT) |

## How to use
1. `pip install reportlab` then `python scripts/make_data.py`.
2. `python scripts/sieve_check.py` → 10 of 12 invoices sent to review.
3. `python -m pytest tests` → 5 passed.
4. Build the flow from `docs/build-guide.md` and drop the 12 PDFs into the mailbox or library.

Checked on Microsoft Learn on 2 Jan 2027: the prebuilt invoice model costs 8 Copilot Credits per page when it
runs on Copilot Credits (testing is free); an AI Builder action makes the flow premium; new customers can't buy
AI Builder capacity add-ons, AI Builder trials are discontinued, and licences bought or renewed from
1 Nov 2026 no longer include seeded AI Builder credits.
