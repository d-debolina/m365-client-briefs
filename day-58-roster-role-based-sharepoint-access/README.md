# Day 58 · ROSTER – Roles, Owners, Sites, Trimmed sharing, Entry & exit, Reviews

**From folder-by-folder sharing to role-based access** in a healthcare SharePoint tenant: audit what is shared today
(Anyone links, "Everyone except external users", leavers, direct grants, broken inheritance), design one site per
department behind a hub, grant access only through Entra role groups, move trackers without breaking their flows,
clean up in approved waves, and run joiners, movers and leavers by role. Built for a fictional company,
**Fabrikam Health Services** (`fabrikam-health.example`).

> Everything here is fictional: people, sites, links, emails. Never put real patient data in a demo tenant.

## What's inside
| Path | What it is |
|---|---|
| `data/current_permissions.csv` | 24 permission entries from the "before" tenant (links, EEEU, direct grants, a guest) |
| `data/current_sp_groups.csv` | SharePoint group members on the old Operations site |
| `data/staff.csv` | 12 staff (10 active, 2 leavers) |
| `data/role_matrix.csv` | department + job title → Entra role group |
| `data/target_sites.csv`, `data/target_access.csv` | the 7 target sites and the group grants |
| `data/dependencies.csv` | lists, flows, Excel and Power BI that must keep working |
| `data/hr_changes.csv` | 2 joiners, 1 mover, 2 leavers to process |
| `docs/build-notes.md` | audit sources, design, waves, the joiner/leaver flow, review, test plan |
| `scripts/roster.py` | offline twin: `audit`, `plan`, `jml`, `provision`, `all` |
| `scripts/make_data.py` | regenerates the CSVs |
| `out/` | `audit-findings.csv`, `audit-summary.md`, `group_membership.csv`, `access-diff.csv`, `change-waves.csv`, `jml-actions.csv`, `provision.ps1` |
| `tests/test_roster.py` | 5 tests |
| `architecture.*` | diagram (PNG / SVG / editable DOT); `scripts/diagram.py` redraws it |

## How to use
1. `python scripts/roster.py audit` → 45 findings (12 High): 2 Anyone links, 1 EEEU grant, 5 leaver entries, 1 guest on PHI
2. `python scripts/roster.py plan` → 23 group memberships, an access diff per person (41 reductions for active staff,
   mostly from org-wide links) and 69 changes in 5 waves for sign-off
3. `python scripts/roster.py jml` → group adds/removes for the joiners, the mover and the leavers
4. `python scripts/roster.py provision` → `out/provision.ps1`, a Graph + PnP + SPO sample (untested)
5. `python -m pytest tests` → 5 passed

Standard library only. Checked on Microsoft Learn on 16 Dec 2026: data access governance reports, site access reviews
and Restricted access control are SharePoint Advanced Management features (included with Microsoft 365 Copilot
licences, otherwise an add-on); Entra dynamic membership groups need Entra ID P1 per member; Entra access reviews need
Entra ID P2 / ID Governance; Microsoft's HIPAA BAA comes through the Product Terms and Data Protection Addendum.
