# Day 44 · ANCHOR – Align, Network, Control, Harden, Observe, Record

A review-and-setup kit for **putting Copilot Studio on a proper footing next to an existing Azure estate**:
three environments, VNet subnet delegation, data policies, pay-as-you-go billing linked to the right
subscription, Key Vault secrets, Application Insights, and a gap report you can rerun until it's clean.
Built for a fictional client, **Fabrikam Outdoor Play**.

> Everything here is fictional: no real tenant, subscription, IP plan or person.

## What's inside
| Path | What it is |
|---|---|
| `data/readiness_checks.csv` | 24 controls at tenant, environment and agent level, grouped by the ANCHOR areas |
| `data/fabrikam_current_state.json` | What the (fictional) review found |
| `data/environment_plan.json` | Target Dev/Test/Prod, environment group, VNets, Key Vault, App Insights |
| `data/data_policy.json` | Data policy for Test/Prod including Copilot Studio knowledge, channel and auth entries |
| `scripts/anchor_gap_check.py` | Compares current vs target, writes `docs/gap-report-fabrikam.md`, exit code 1 if High gaps |
| `scripts/subnet_size.py` | Delegated subnet size from the Microsoft Learn rule of thumb, with growth headroom |
| `scripts/make_sample_data.py` | (Re)creates the data |
| `docs/setup-runbook.md` | The order of work, step by step |
| `docs/agent-health.kql` | Starter Application Insights queries |
| `docs/handover-template.md` | What the client gets at the end |
| `tests/test_anchor.py` | 8 tests |
| `architecture.*` | Diagram (PNG / SVG / editable DOT) |

## How to use
1. `python scripts/make_sample_data.py`
2. `python scripts/anchor_gap_check.py` → 3 of 24 controls in place, 9 High and 12 Medium gaps
3. `python scripts/subnet_size.py 1 2` → /26 for each enterprise policy
4. `python -m pytest tests`
5. Replace the current-state file with your own findings and rerun until there are no High gaps.

Features, preview flags and prices were checked on Microsoft Learn and Microsoft's pages on 5 Dec 2026; re-check before you publish or quote.
