# Day 55 · TARMAC – Trigger, Archive, Read, Map, Append, CSV

Booking-confirmation emails from two air-freight booking platforms become **one clean row each** in an
Excel table on SharePoint, and every evening the table becomes the **25-column CSV** an ERP's bulk upload
expects. The PDFs are archived first, fields are read with plain Power Automate expressions (no AI credits),
IATA airport codes become UN/LOCODEs, and anything that doesn't pass the checks goes to a person instead of
the ERP. Built for a fictional forwarder, `contoso-freight.example`.

> Everything here is fictional: the forwarder, the two booking platforms ("AeroBook", "FreightGrid"),
> customers (Contoso, Fabrikam, Northwind), references and waybill numbers. Airport codes are real public codes;
> check every UN/LOCODE against the official UNECE list before you rely on it.

## What's inside
| Path | What it is |
|---|---|
| `data/emails/` | 6 sample confirmations: 3 clean, 1 wrong MAWB check digit, 1 unknown airport, 1 duplicate |
| `data/erp_columns.csv` | The 25 ERP upload columns, formats and which are required |
| `data/iata_to_locode.csv` | IATA → UN/LOCODE lookup (with "check" notes where ERPs often expect a city code) |
| `data/senders.csv` | Which sender uses which email layout |
| `data/clients.csv` | Customer reference prefix → shipper / consignee codes |
| `scripts/tarmac.py` | `run` parses the emails exactly like the flow; `expressions` prints the flow expressions |
| `docs/expressions.md` | Generated Power Automate expressions, one per field and layout |
| `docs/flow-build.md` | Step-by-step flow build, settings that matter and connector limits |
| `out/` | `erp_upload.csv` (3 rows), `exceptions.csv` (3), `run-report.md` |
| `tests/test_tarmac.py` | 4 tests |
| `architecture.*` | Diagram (PNG / SVG / editable DOT); `scripts/diagram.py` redraws it |

## How to use
1. `python scripts/tarmac.py run` → 3 rows ready, 3 held back (check digit, unknown airport, duplicate)
2. `python scripts/tarmac.py expressions > docs/expressions.md`
3. `python -m pytest tests` → 4 passed
4. Build the flow with `docs/flow-build.md`

Standard library only. The Python twin lets you test a new email layout in seconds before you touch the flow.
The flow expressions are untested samples: run them against your own sample emails in a trial tenant first.
