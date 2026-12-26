# CHALK – Fabric pipeline design

Checked on Microsoft Learn, 26 Dec 2026.

## Items in the workspace (dev → test → prod via deployment pipelines)
| Item | Purpose |
|---|---|
| Lakehouse `chalk_lh` | `raw/` JSON as received, `bronze_attendance`, `quarantine`, `dq_results`, star tables |
| Pipeline `pl_chalk_daily` | Copy (REST) → Notebook (checks + star) → Semantic model refresh |
| Notebook `nb_harmonise` | The rules in `scripts/chalk.py` in PySpark: DQ checks, quarantine with reason, star schema |
| Semantic model `CHALK` | Import (or Direct Lake) over the star tables; measures in `dax/measures.dax`; RLS in `dax/rls-roles.dax` |
| Reports | Programme, Area, School, Partner (row-level) · Funder (aggregate model, suppressed counts) |

## Step 1 – Copy activity (Collect)
- Source: **REST** connection, relative URL `attendance?term=…`, GET.
- **Pagination rules**: `AbsoluteUrl = $.nextLink`; end when `nextLink` is empty. (REST pagination isn't
  supported when the top-level response is a JSON array, so the API must return an object with `value`.)
- Request interval: 500 ms to stay inside the API's rate limit.
- Destination: Lakehouse **Files** `raw/yyyy/MM/dd/` as-is (keep the evidence), then a second copy to the
  `bronze_attendance` table with schema mapping.
- Credentials: keep the API key in Azure Key Vault and confirm how the Fabric REST connection will read it before go-live (re-check on Microsoft Learn). Nobody pastes keys into activities.

## Step 2 – Notebook (Harmonise + Aggregate)
Checks, in this order (first failing rule wins, row goes to `quarantine` with the reason):
duplicate `attendanceId` · unknown pupil · missing/unknown activity · school ≠ pupil's school ·
hours outside 0–4 · session date after the load date. Write one row per rule to `dq_results`
(`LoadDate`, `Rule`, `RowCount`). Fail the pipeline if more than 2% of rows are quarantined.

Star schema: `dim_school`, `dim_pupil` (pseudonymous key, year group, target group – no names),
`dim_activity` (with partner), `dim_date`, `fact_participation` (one row per pupil per session).

## Step 3 – Refresh
Semantic model refresh activity after the notebook succeeds; Teams/Outlook alert on failure.

## Five audiences
| Audience | How they get it | What they see |
|---|---|---|
| Programme team | Workspace **Viewer** or app | Everything |
| Area leads | App audience "Areas" | Their area's schools |
| School leads | App audience "Schools" | Their school only |
| Delivery partners | App audience "Partners" | Their activities only |
| Funders | Separate aggregate report | School × activity counts, `<5` suppressed, no pupil rows |

Builders (Admin/Member/Contributor) bypass RLS, so only the UK team that may see real data gets those roles.
Turn off "export underlying data" for the row-level reports; allow summarised export only.
