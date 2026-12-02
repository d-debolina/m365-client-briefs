"""GUIDE retrieval core, runnable offline with no Azure: role filter -> keyword + (stand-in) semantic ranking
-> Reciprocal Rank Fusion -> freshness rules -> cited, dated evidence list.
In production the two rankers are PostgreSQL full-text search and pgvector (see sql/schema.sql);
here they are small Python stand-ins so you can see the logic and test it."""
import json, math, re, pathlib, datetime as dt
from collections import Counter

ROOT = pathlib.Path(__file__).resolve().parents[1]
TODAY = dt.date(2026, 12, 1)
# Freshness: how long each source type stays trustworthy (days). Older chunks are flagged, not hidden.
MAX_AGE = {"supplier_email": 365, "voice_note": 270, "fact_sheet": 540, "publication": 730, "sharepoint_doc": 730}
SYN = {"summer": ["june", "july", "august"], "quiet": ["calm", "calmer", "quietest"], "family": ["connecting"]}

def load():
    return [json.loads(l) for l in open(ROOT / "data" / "corpus.jsonl")]

STOP = {"the", "a", "an", "in", "for", "of", "to", "is", "are", "on", "at", "and", "what", "where", "should", "i", "it", "be", "this", "with"}

def stem(w):
    """Crude stand-in for PostgreSQL's English stemmer (quietest -> quiet, rooms -> room)."""
    for suf in ("est", "er", "s"):
        if w.endswith(suf) and len(w) > len(suf) + 3:
            return w[: -len(suf)]
    return w

def tokens(t):
    return [stem(w) for w in re.findall(r"[a-z0-9']+", t.lower()) if w not in STOP]

def keyword_rank(q, chunks):
    qt = set(tokens(q))
    scored = [(sum(1 for t in tokens(c["text"]) if t in qt), c) for c in chunks]
    return [c for s, c in sorted(scored, key=lambda x: -x[0]) if s > 0]

def semantic_rank(q, chunks):
    """Stand-in for vector similarity: keyword overlap after synonym expansion, cosine on counts."""
    qt = tokens(q)
    for t in list(qt): qt += SYN.get(t, [])
    qv = Counter(qt)
    def cos(c):
        cv = Counter(tokens(c["text"]))
        dot = sum(qv[k] * cv[k] for k in qv)
        return dot / (math.sqrt(sum(v*v for v in qv.values())) * math.sqrt(sum(v*v for v in cv.values())) or 1)
    scored = [(cos(c), c) for c in chunks]
    return [c for s, c in sorted(scored, key=lambda x: -x[0]) if s > 0]

def rrf(*lists, k=60):
    score = {}
    for lst in lists:
        for rank, c in enumerate(lst, 1):
            score[c["chunk_id"]] = score.get(c["chunk_id"], 0) + 1 / (k + rank)
    return score

def age_days(c):
    return (TODAY - dt.date.fromisoformat(c["source_date"])).days

def search(q, role="advisor", top=5):
    chunks = [c for c in load() if role in c["allowed_roles"]]          # security trim FIRST
    fused = rrf(keyword_rank(q, chunks), semantic_rank(q, chunks))
    by_id = {c["chunk_id"]: c for c in chunks}
    out = []
    for cid, s in fused.items():
        c = dict(by_id[cid]); a = age_days(c)
        c["stale"] = a > MAX_AGE[c["source_type"]]
        c["score"] = s * (0.5 if c["stale"] else 1.0) * (1 + 0.15 * (a < 90))  # recency boost, stale penalty
        out.append(c)
    return sorted(out, key=lambda c: -c["score"])[:top]

def evidence(q, role="advisor"):
    lines = []
    for c in search(q, role):
        flag = " (STALE - do not rely on it)" if c["stale"] else ""
        lines.append(f"[{c['chunk_id']}] {c['source_type']} · {c['source_date']}{flag}: {c['text']}")
    return "\n".join(lines)

if __name__ == "__main__":
    import sys
    q = " ".join(sys.argv[1:]) or "Where should I book a client in Paris this summer, somewhere quiet?"
    print(q, "\n"); print(evidence(q))
