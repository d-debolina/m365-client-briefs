"""File-naming convention for evidence saved to SharePoint, plus a SHA-256 hash for the evidence log.
Usage: python scripts/evidence_name.py APR-2701 REC deed 2027-05-20 path/to/file.pdf"""
import hashlib, re, sys

def evidence_name(assignment_id, source_id, doc_type, retrieved, ext="pdf"):
    clean = lambda s: re.sub(r"[^A-Za-z0-9-]", "", s.replace(" ", "-"))
    return f"Evidence/{clean(assignment_id)}/{clean(assignment_id)}_{clean(source_id)}_{clean(doc_type)}_{retrieved}.{ext.lower()}"

def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""): h.update(chunk)
    return h.hexdigest()

if __name__ == "__main__":
    a, s, d, r = sys.argv[1:5]
    print(evidence_name(a, s, d, r))
    if len(sys.argv) > 5: print("sha256:", sha256(sys.argv[5]))
