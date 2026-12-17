# Day 61 · REPLAY – Route, Export, Place, Label, Audit, Yield

**Teams meeting recordings and transcripts copied automatically to the right SharePoint library, by meeting type.**
A fictional consultancy, **Fabrikam Consulting** (`fabrikam-consulting.example`), records client, board, training,
stand-up and HR meetings. Recordings land in each organiser's OneDrive and expire after 120 days. REPLAY routes each
recording (and its transcript as a separate file) to the right library by a subject prefix or the organiser's group,
skips duplicates, sends anything it can't place to a triage channel, and labels the target library for retention.

> Everything here is fictional: people, meetings, transcripts and IDs.

## What's inside
| Path | What it is |
|---|---|
| `data/routing_rules.csv` | 5 rules: `[CLIENT-xxx]`, `[BOARD]`, `[TRAIN]`, `[OPS]` prefixes and the HR organiser group |
| `data/organizers.csv` | 5 fictional organisers and their groups |
| `data/notifications.json` | 10 "recording available" notifications (one duplicate, one private-channel meeting, one with no rule, one without transcript) |
| `data/copy_log.csv` | the idempotency log |
| `data/transcripts/*.vtt` | 2 WebVTT transcripts with speaker tags |
| `docs/flow-build.md` | Option A (OneDrive trigger, no premium) vs Option B (Graph + one flow), retention, gotchas |
| `docs/app-access-policy.ps1` | sample application access policy for the Graph app (untested) |
| `scripts/replay.py` | offline twin: routing, safe file names, dedupe, VTT → readable Markdown |
| `scripts/make_data.py` | regenerates the data |
| `out/` | `copy-plan.csv`, `triage.csv`, `transcripts/*.md` |
| `tests/test_replay.py` | 5 tests |
| `architecture.*` | diagram (PNG / SVG / editable DOT); `scripts/diagram.py` redraws it |

## How to use
1. `python scripts/replay.py` → 7 recordings to copy (3.1 GB), 3 to triage (duplicate, private channel, no rule), 2 transcripts as Markdown
2. Edit `data/routing_rules.csv` and run again to test new rules before you change the SharePoint list
3. `python -m pytest tests` → 5 passed

Standard library only. Checked on Microsoft Learn on 17 Dec 2026: recordings are stored in the organiser's OneDrive
(channel meetings: the channel's SharePoint site) and expire after 120 days by default; captions aren't fully supported
after a recording is moved or copied; Graph recordings/transcripts with application permissions need an application
access policy; transcript change notifications for a user's meetings don't cover private channel meetings; two tenant
switches (Graph access to transcripts, speaker attribution) can block transcript content.
