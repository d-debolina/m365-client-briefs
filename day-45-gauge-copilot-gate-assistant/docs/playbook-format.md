# How to write the playbook so an assistant can check it

One file per gate (`gate-G2-requirements.docx` or `.md`) in the project library, not one big workbook.
Small, single-purpose files are easier for retrieval to find and quote.

Each gate file has the same four headings, in this order:

```
# G2 Requirements signed off

## Exit criteria
- G2-C1 | Requirements document v1.0 published | Evidence: file in the project library
- G2-C2 | No Blocking items in the open questions log | Evidence: status file, blocking = 0
- G2-C3 | Business owner signs off | Evidence: WRITTEN approval from Alex Wilber
- G2-C4 | Service lead signs off | Evidence: WRITTEN approval from Adele Vance

## Approvers
- Alex Wilber (Business owner)
- Adele Vance (Service lead)

## What counts as approval
- Counts: "I approve", "approved", "I sign off" in an email, an approval record or a signed file.
- Never counts: "sounds good", "looks good", a thumbs-up, a spoken yes in a meeting.

## Plays
- P-G2-1 | for G2-C2 | Book a 30-minute decision session per blocking question; log the decision.
- P-G2-2 | for G2-C3 | Turn a verbal OK into a written one: ask for a confirmation email.
- P-G2-3 | for G2-C4 | Send the sign-off request with the changed sections highlighted.
```

Why this shape works
- **IDs on everything** (G2-C3, P-G2-2) let the answer cite exactly which criterion and which play it used.
- **Evidence written next to each criterion** tells the assistant what to look for, so it doesn't decide by itself.
- **"What counts as approval" repeated in the gate file** backs up the agent instructions.
- Keep each file short (one to two pages). Avoid tables split over pages and images of text.

`data/playbook.json` in this folder is the same playbook as data, used by `scripts/gate_check.py`.
