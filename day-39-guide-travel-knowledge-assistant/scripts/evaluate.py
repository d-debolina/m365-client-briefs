"""Tiny evaluation harness: each question lists the chunk that MUST be in the 5-chunk evidence pack and chunks that must NOT appear."""
import csv, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from guide import search
ROOT = pathlib.Path(__file__).resolve().parents[1]

def run():
    ok = 0; rows = list(csv.DictReader(open(ROOT / "eval" / "eval-questions.csv")))
    for row in rows:
        hits = search(row["question"], row["role"])
        ids = [h["chunk_id"] for h in hits]
        must = row["must_cite"] in ids if row["must_cite"] else True
        never = row["must_not_return"] not in ids if row["must_not_return"] else True
        stale_flag = all(h["stale"] for h in hits if h["chunk_id"] == row["must_flag_stale"]) if row["must_flag_stale"] else True
        passed = must and never and stale_flag; ok += passed
        print(("PASS" if passed else "FAIL"), "|", row["question"], "| evidence:", ids)
    print(f"\n{ok}/{len(rows)} passed"); return ok == len(rows)

if __name__ == "__main__":
    sys.exit(0 if run() else 1)
