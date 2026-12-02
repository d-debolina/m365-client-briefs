"""Simulates the TRUSS inbound pattern: webhook -> staging row -> idempotent upsert into the Job hub.
Rules (the same ones the Power Automate flow implements):
 1. Staging key = event_id. A duplicate delivery is recorded once and skipped.
 2. Job lookup = External Reference alternate key (system + external_id) -> job_id.
 3. Last-writer-wins on updated_at: an older event never overwrites newer data.
 4. Unknown external id -> parked as 'Needs mapping' for a person, never a silent new job."""
import csv, json, pathlib
D = pathlib.Path(__file__).resolve().parents[1] / "data"

def load():
    jobs = {r["job_id"]: dict(r, last_synced_at="") for r in csv.DictReader(open(D / "jobs.csv"))}
    keymap = {(r["system"], r["external_id"]): r["job_id"] for r in csv.DictReader(open(D / "external_refs.csv"))}
    return jobs, keymap, json.load(open(D / "webhook-events.json"))

def process(events, jobs, keymap):
    staging, log = {}, []
    for e in events:
        if e["event_id"] in staging:
            log.append((e["event_id"], "duplicate-skipped")); continue
        staging[e["event_id"]] = e
        jid = keymap.get((e["system"], e["external_id"]))
        if not jid:
            log.append((e["event_id"], "needs-mapping")); continue
        job = jobs[jid]
        if job["last_synced_at"] and e["updated_at"] <= job["last_synced_at"]:
            log.append((e["event_id"], f"stale-ignored:{jid}")); continue
        job["status"] = e["payload"]["stage"]; job["cost_to_date"] = e["payload"]["cost_to_date"]
        job["last_synced_at"] = e["updated_at"]
        log.append((e["event_id"], f"upserted:{jid}"))
    return log

if __name__ == "__main__":
    jobs, keymap, events = load()
    for eid, outcome in process(events, jobs, keymap):
        print(f"{eid:10} {outcome}")
