# Day 54 · HAVEN – Hosted desktops, Access rules, Vaulted files, Exits closed, No-surprise costs

A **secure remote office for a small accounting firm**: Windows 365 Business Cloud PCs for three remote staff,
the office's existing PCs for two local staff, one set of files in SharePoint, and controls so remote staff can't
copy client files to a personal laptop, personal email or anywhere else. Built on Microsoft 365 Business Premium
for a fictional firm on `contoso-haven.example`.

> Everything here is fictional: firm, people, apps ("Ledgerly Desktop", "Taxwise Pro"), domains and sizes.

## What's inside
| Path | What it is |
|---|---|
| `data/users.csv` | 5 people (3 remote, 2 office) + 2 emergency access accounts |
| `data/apps.csv` | What runs on the Cloud PCs and how much RAM it wants |
| `data/storage.csv` | Sites, OneDrive and mailboxes to protect with Microsoft 365 Backup |
| `data/prices.json` | US list prices checked 12 Dec 2026 (re-check before you quote) |
| `data/controls-draft.json` | A first draft with typical mistakes, for the checker |
| `config/controls.json` | The target configuration (Conditional Access, redirection, SharePoint, DLP, backup) |
| `config/ca-office365-cloudpc-only.json` | Graph-shaped "Office 365 only from a Cloud PC" policy (report-only, placeholders) |
| `scripts/haven.py` | `size`, `check`, `handover` |
| `docs/runbook.md` | Four-day implementation order, plus notes on accounting company files |
| `out/` | Generated sizing and cost sheet, control check, handover checklist |
| `tests/test_haven.py` | 4 tests |
| `architecture.*` | Diagram (PNG / SVG / editable DOT); `scripts/diagram.py` redraws it |

## How to use
1. `python scripts/haven.py size` → 3 Cloud PCs, about \$227 a month in licences → `out/sizing-and-cost.md`
2. `python scripts/haven.py check --config data/controls-draft.json` → 10 FAIL, 3 WARN (clipboard still allowed,
   the Cloud-PC-only policy would lock users out of their own Cloud PC, break-glass not excluded, SharePoint open to
   unmanaged devices, auto-forwarding on, no DLP, no backup…)
3. `python scripts/haven.py check` → the target config: 0 FAIL → `out/control-check.md`
4. `python scripts/haven.py handover` → `out/handover-checklist.md`
5. `python -m pytest tests` → 4 passed

Standard library only. The checker is a teaching model of the configuration, not a tenant scan.
Features and licensing were checked on Microsoft Learn on 12 Dec 2026: Windows 365 Business Cloud PCs can be
enrolled in Intune when users have an Intune licence; clipboard, drive, printer and USB redirection are disabled by
default on new Cloud PCs; Endpoint DLP needs an E5-level licence, so this design uses Cloud PC redirection controls
plus DLP for Exchange, SharePoint and OneDrive, which Business Premium includes.
