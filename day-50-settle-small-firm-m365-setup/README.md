# Day 50 · SETTLE – Switch, Email auth, Tighten sign-in, Take in laptops, Library, Extension

A kit for a **3-person firm** that stays in its Microsoft 365 tenant but wants it done properly in about 12 hours:
a **new primary email domain** with the old addresses kept as aliases, **SPF, DKIM and DMARC**, **MFA and
Conditional Access** with emergency access accounts, **existing laptops into Intune without a reset**, one
**SharePoint site**, and the **office phone line in Teams** (auto attendant + shared voicemail).
Built for a fictional firm on `fabrikam-cpa.example`.

> Everything here is fictional: firm, people, domains, phone number and laptops.

## What's inside
| Path | What it is |
|---|---|
| `data/tenant.json` | The firm's setup: users, admin roles, laptops, DNS, SharePoint folders, phone (with planted problems) |
| `scripts/settle.py` | `preflight` (licence, emergency access, DNS, laptops, porting), `dns` (record set + DMARC stage), `checklist`, `handover` |
| `scripts/check-mail.ps1` | Exchange Online: primary on the new domain, old alias kept, DKIM CNAME targets |
| `docs/runbook.md` | The 12-hour order of work, step by step |
| `out/test-checklist.md` · `out/handover.md` | Generated test checklist and client write-up |
| `scripts/diagram.py` | Recreate the diagram |
| `tests/test_settle.py` | 6 tests |
| `architecture.*` | Diagram (PNG / SVG / editable DOT) |

## How to use
1. `python scripts/settle.py preflight` → 3 BLOCK (no emergency accounts, a laptop without a known local admin, porting documents missing), 3 WARN, 2 INFO. Exit 1 until fixed.
2. `python scripts/settle.py dns --dmarc none` → records for the new domain; rerun with `quarantine`, then `reject`.
3. `python scripts/settle.py checklist` and `python scripts/settle.py handover`
4. `python -m pytest tests` → 6 passed
5. In a trial tenant: follow `docs/runbook.md`.

Licensing and features were checked on Microsoft Learn on 9 Dec 2026 (Conditional Access needs Entra ID P1,
Intune and P1 are in Business Premium, auto attendants need a free Teams Phone Resource Account licence, the
US & Canada port wizard is in preview). Re-check before you quote.
