# Day 83 · PORCH – People, Org chart, Rota calendar, Company news, How-we-work SOPs

A branded SharePoint Online intranet for a property management and restoration company of under 20 people across
three offices: company news, a company calendar (paid holidays, approved time off, approved remote work, court dates
and council meetings), an SOP library with review dates, a staff directory and org chart from Entra ID, and simple,
granular permissions. Out-of-the-box web parts plus one standard-connector flow, so the team can run it themselves.

> All data is fictional (Fabrikam-style names, `.example` addresses, invented offices and events).

## What's inside
| Path | What it is |
|---|---|
| `site/site-plan.md` | Navigation, pages and the web parts on each, branding options, what we deliberately don't build |
| `site/list-schema.md` | Company Calendar, Time Off requests (own-items-only), SOP library (content approval), HR library |
| `flow/time-off-to-calendar.md` | PORCH-1: request → manager approval → "Name – Away" on the calendar, private reason never copied |
| `data/staff.csv` | 17 fictional staff with job title, team, office and manager |
| `data/time-off-requests.csv`, `data/company-events.csv` | Calendar inputs (approved, pending and rejected requests) |
| `data/sop-register.csv` | 6 SOPs with owners and review cycles |
| `data/permissions-matrix.csv` | Who gets what, per area |
| `scripts/porch.py` | Rules model → `out/calendar.csv`, `out/org-chart.md`, `out/sop-reviews.csv`, `out/permission-check.md` |
| `tests/test_porch.py` | 6 tests |
| `scripts/make_data.py`, `scripts/diagram.py` | Regenerate the data and the diagram |
| `architecture.*` | Diagram (PNG / SVG / editable DOT) |

## How to use
1. `python scripts/porch.py` → 7 calendar entries (pending/rejected requests left out), 3 overdue SOPs, permission check clean.
2. `python -m pytest tests` → 6 passed.
3. Build the site from `site/site-plan.md` and `site/list-schema.md`, fill Manager in Entra ID, then build PORCH-1.

Checked on Microsoft Learn on 30 Dec 2026: the Events web part can show events from a specific list; the SharePoint
brand center is set up by a Global Administrator and custom brand fonts need the public CDN (font files become publicly reachable).
