# RIGOR · Milestone 1 validation report

Workbook: 10 lists, 115 fields (74 in the main register), 84 views.

Findings: **1 High**, 7 Medium, 12 Low, 1 Info.

High = must be agreed with the client before the build. Nothing here redesigns the approved system; each item is a question for written approval.

| Severity | Where | Rule | Finding |
|---|---|---|---|
| High | ResearchRegister › Portfolio - everything | R3 lookup threshold | 13 lookup/person joins (limit 12) – the view will fail to load |
| Medium | ResearchRegister › Archived | R4 index the filter column | filters on ArchivedOn, which isn't indexed – fine today, breaks past 5,000 items |
| Medium | ResearchRegister › Awaiting approval | R4 index the filter column | filters on ApprovalOutcome, which isn't indexed – fine today, breaks past 5,000 items |
| Medium | ResearchRegister › Closed this year | R4 index the filter column | filters on ActualEnd, which isn't indexed – fine today, breaks past 5,000 items |
| Medium | ResearchRegister › Funded | R4 index the filter column | filters on Funder, which isn't indexed – fine today, breaks past 5,000 items |
| Medium | ResearchRegister › Partnered | R4 index the filter column | filters on LeadPartner, which isn't indexed – fine today, breaks past 5,000 items |
| Medium | ResearchRegister › Search by keyword | R4 index the filter column | filters on Keywords, which isn't indexed – fine today, breaks past 5,000 items |
| Medium | ResearchRegister › Search by keyword | R4 contains filter | 'contains' can't use an index; use search or a choice/tag column |
| Info | ResearchRegister | R10 confidentiality | 8 of 25 sample projects are Confidential. Item-level permissions work, but each one is a unique security scope (hard limit 50,000 per list; keep it in the low thousands). Propose a separate restricted library for confidential documents – needs written approval because it changes the approved design. |

Plus 12 Low findings (non-indexed filters on small supporting lists) in `validation-findings.csv`.
