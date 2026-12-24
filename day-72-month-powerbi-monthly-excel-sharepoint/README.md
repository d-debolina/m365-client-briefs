# Day 72 · MONTH – Monthly files, One folder, No copy-paste, Trends, Hands-free

A Power BI dashboard built on a SharePoint folder where someone drops one Excel workbook a month.
One Power Query combines every `Sales_YYYY-MM.xlsx`, takes the month from the file name, survives a renamed
or extra column, ignores copies, and refreshes on a schedule in the Power BI service with no gateway.

> Everything here is fictional: products (Contoso / Fabrikam), regions and numbers.

## What's inside
| Path | What it is |
|---|---|
| `data/Monthly Sales/` | 6 monthly workbooks (Jan–Jun 2027) + a stray copy + a note. April renamed `Revenue` to `Sales Amount`; May added `Notes` |
| `powerquery/MonthlySales.pq` | The whole M query: navigate, filter by name pattern, read table `Sales`, map aliases, type |
| `dax/measures.dax` | Revenue, MoM %, YTD, Latest Month, "Data through" card, Files loaded |
| `docs/folder-rules.md` | One page for whoever drops the files |
| `scripts/month.py` | Teaching model of the same rules: `check` and `combine` |
| `out/` | `combined.csv` (384 rows) and `month-summary.md` |
| `tests/test_month.py` | 5 tests |
| `architecture.*` | Diagram (PNG / SVG / editable DOT); `scripts/diagram.py` redraws it |

## How to use
1. `python scripts/month.py check` → 6 files used, 2 skipped, April's renamed column mapped, May's extra column noted.
2. `python scripts/month.py combine` → `out/combined.csv` and a month-on-month table.
3. `python -m pytest tests` → 5 passed.
4. Upload `data/Monthly Sales/` to a SharePoint library in a trial tenant, paste `powerquery/MonthlySales.pq` into a
   blank query in Power BI Desktop, change the two parameters, load, add the measures, publish, set scheduled refresh.

Checked on Microsoft Learn on 24 Dec 2026: SharePoint folder connector and `SharePoint.Contents` (GA; recommended for
sites with many files); file names with `#`, `%` or `$` can cause authentication errors; shared capacity (Pro) allows up
to 8 scheduled refreshes a day and refreshes must finish within 2 hours; scheduled refresh pauses after two months
without report views. The SharePoint browse experience in Power Query Online's get data is in preview.
