# Day 53 · CANOPY – Catalogue, Approvals, Notifications, Originals internal, Previews, Your requests

A **searchable SharePoint catalog of engineering drawings that customers can open through a link**: an internal
library keeps the originals and sealed drawings; a separate customer site holds watermarked, flattened previews with
customer-safe columns and filtered views; a Microsoft Forms request form and a standard Power Automate flow turn
"I want this one" into a tracked request for the engineers. Built for a fictional engineering firm.

> Everything here is fictional: firm, clients, job numbers, seals and drawings.

## What's inside
| Path | What it is |
|---|---|
| `data/designs.csv` | 30 carport designs with metadata (type, size, wind, snow load, region, client, job number, sealed) – 5 rows have deliberate mistakes |
| `data/originals/` | 6 sample "original" drawings (PDF) with a title block showing job number, client and seal |
| `scripts/canopy.py` | `samples`, `check` (metadata QA), `previews` (watermark, hide title block, **flatten**, customer-safe CSV) |
| `scripts/provision.ps1` | PnP PowerShell: internal library, customer catalog, columns, views, sharing settings, upload |
| `docs/request-and-sharing.md` | Two-site design, request form questions, flow steps, tagging the back catalogue |
| `out/` | `tagging-report.md`, `catalog-import.csv`, `previews/*.pdf` |
| `tests/test_canopy.py` | 4 tests |
| `architecture.*` | Diagram (PNG / SVG / editable DOT); `scripts/diagram.py` redraws it |

## How to use
1. `python scripts/canopy.py samples` (already done; re-run to regenerate the fictional data).
2. `python scripts/canopy.py check` → 5 issues in `out/tagging-report.md`.
3. `python scripts/canopy.py previews` → 25 customer-safe rows, 5 previews (needs `pypdf`, `reportlab` and `pdftoppm` from poppler).
4. `python -m pytest tests` → 4 passed.
5. In a trial tenant: run `scripts/provision.ps1` (PnP.PowerShell + your own app registration), then build the form and flow from `docs/`.

Why flatten? A white box drawn over the title block **hides** the job number and client but the text is still in the PDF
and can be copied out. `previews` re-renders each page as an image, and a test checks that no text survives.
The PowerShell is an untested sample. Sharing, Forms and block-download behaviour were checked on Microsoft Learn on 11 Dec 2026.
