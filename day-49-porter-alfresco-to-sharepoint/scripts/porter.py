"""PORTER: assess, plan and validate an Alfresco -> SharePoint Online migration (offline, read-only).

  python scripts/porter.py assess              # risk report from the inventory
  python scripts/porter.py plan                # waves per site with size, versions and blockers
  python scripts/porter.py validate --site finance --target out/target_manifest_finance.csv

SharePoint limits used here were checked on Microsoft Learn on 9 Dec 2026 (see README).
"""
import argparse, csv, json, pathlib, sys
from collections import Counter, defaultdict

ROOT = pathlib.Path(__file__).resolve().parents[1]
MAX_PATH = 400                 # full decoded path incl. file name
MAX_FILE = 250 * 1024**3       # 250 GB per file
DEFAULT_MAJOR_VERSIONS = 500   # tenant default (manual) unless you change it
INVALID = set('"*:<>?/\\|')
TARGET_PREFIX = "https://contoso.sharepoint.com/sites/{site}/Shared Documents"


def load(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def target_path(r):
    rel = r["path"].split("documentLibrary", 1)[1]
    return TARGET_PREFIX.format(site=r["site"]) + rel


def known_users():
    return {a["alfresco_authority"] for a in load(ROOT / "data" / "authority_map.csv")}


def required_props():
    req = defaultdict(list)
    for m in load(ROOT / "data" / "content_model_map.csv"):
        if m["required"] == "yes" and m["alfresco_property"]:
            req[m["sp_content_type"]].append(m["alfresco_property"])
    return req


def ctype_for(node_type):
    for m in load(ROOT / "data" / "content_model_map.csv"):
        if m["alfresco_type_or_aspect"] == node_type and not m["alfresco_property"]:
            return m["sp_content_type"]
    return None


def issues_for(r, users, req):
    out = []
    name = r["name"]
    if any(c in INVALID for c in name):
        out.append(("BLOCK", "invalid-characters", "rename before transfer"))
    if name.startswith("~$"):
        out.append(("SKIP", "lock-file", "Office lock file, do not migrate"))
    elif name.startswith("~"):
        out.append(("BLOCK", "leading-tilde", "rename"))
    if name.rstrip() != name or pathlib.PurePosixPath(name).stem.endswith(" "):
        out.append(("WARN", "trailing-space", "trim the name"))
    if len(target_path(r)) > MAX_PATH:
        out.append(("BLOCK", "path-too-long", f"{len(target_path(r))} chars > {MAX_PATH}; flatten folders"))
    if int(r["size_bytes"]) > MAX_FILE:
        out.append(("BLOCK", "file-too-large", "> 250 GB; archive elsewhere or split"))
    if int(r["versions"]) > DEFAULT_MAJOR_VERSIONS:
        out.append(("WARN", "deep-versions", f"{r['versions']} versions > {DEFAULT_MAJOR_VERSIONS} library limit; decide: raise limit or keep last {DEFAULT_MAJOR_VERSIONS}"))
    if r["inherits"] == "false":
        out.append(("WARN", "unique-permissions", "broken inheritance; map ACL"))
        for ace in filter(None, r["acl"].split(";")):
            who = ace.split(":")[0]
            if who not in users:
                out.append(("BLOCK", "unmapped-authority", f"{who} has no SharePoint principal"))
    for who in (r["created_by"], r["modified_by"]):
        if who not in users:
            out.append(("WARN", "leaver-author", f"{who} -> map to a 'former employee' account or System Account"))
            break
    ctype = ctype_for(r["node_type"])
    if not ctype:
        out.append(("BLOCK", "unmapped-type", r["node_type"]))
    else:
        props = dict(p.split("=", 1) for p in r["properties"].split(";") if "=" in p)
        for p in req.get(ctype, []):
            if p in props and not props[p]:
                out.append(("WARN", "missing-required-value", f"{p} empty; default or ask owner"))
    return out


def assess(rows):
    users, req = known_users(), required_props()
    report, sev = [], Counter()
    for r in rows:
        for level, code, hint in issues_for(r, users, req):
            report.append({"node_id": r["node_id"], "site": r["site"], "name": r["name"], "level": level, "code": code, "hint": hint})
            sev[level] += 1
    out = ROOT / "out" / "assessment.csv"
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["node_id", "site", "name", "level", "code", "hint"])
        w.writeheader(); w.writerows(report)
    return report, sev


def plan(rows, report):
    blocked = {x["node_id"] for x in report if x["level"] in ("BLOCK", "SKIP")}
    order = ["quality", "projects", "finance", "hr"]  # simplest first, unique permissions last
    waves = []
    for n, site in enumerate(order, 1):
        items = [r for r in rows if r["site"] == site]
        ok = [r for r in items if r["node_id"] not in blocked]
        waves.append({
            "wave": n, "site": site, "items": len(items), "ready": len(ok),
            "held_back": len(items) - len(ok),
            "gb": round(sum(int(r["size_bytes"]) for r in ok) / 1024**3, 2),
            "versions": sum(int(r["versions"]) for r in ok),
            "unique_permission_items": sum(r["inherits"] == "false" for r in items),
        })
    (ROOT / "out" / "waves.json").write_text(json.dumps(waves, indent=2))
    return waves


def validate(rows, site, target_rows, report):
    held = {x["node_id"] for x in report if x["level"] in ("BLOCK", "SKIP")}
    src = {r["node_id"]: r for r in rows if r["site"] == site and r["node_id"] not in held}
    tgt = {t["node_id"]: t for t in target_rows}
    res = {"site": site, "expected": len(src), "target": len(tgt),
           "held_back": sorted(x for x in held if x in {r["node_id"] for r in rows if r["site"] == site}),
           "missing": [], "size_mismatch": [], "version_mismatch": []}
    for nid, r in src.items():
        t = tgt.get(nid)
        if not t:
            res["missing"].append(nid); continue
        if int(t["size_bytes"]) != int(r["size_bytes"]):
            res["size_mismatch"].append(nid)
        if int(t["versions"]) != min(int(r["versions"]), DEFAULT_MAJOR_VERSIONS):
            res["version_mismatch"].append(nid)
    res["pass"] = not (res["missing"] or res["size_mismatch"] or res["version_mismatch"])
    return res


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["assess", "plan", "validate"])
    ap.add_argument("--site", default="finance")
    ap.add_argument("--target", default=str(ROOT / "out" / "target_manifest_finance.csv"))
    a = ap.parse_args(argv)
    rows = load(ROOT / "data" / "alfresco_inventory.csv")
    report, sev = assess(rows)
    if a.cmd == "assess":
        codes = Counter((x["level"], x["code"]) for x in report)
        print(f"{len(rows)} nodes · BLOCK {sev['BLOCK']} · WARN {sev['WARN']} · SKIP {sev['SKIP']}")
        for (lvl, code), c in sorted(codes.items()):
            print(f"  {lvl:5} {code:24} {c}")
        print("-> out/assessment.csv")
        return 1 if sev["BLOCK"] else 0
    if a.cmd == "plan":
        for w in plan(rows, report):
            print(f"Wave {w['wave']} {w['site']:9} ready {w['ready']:4}/{w['items']:<4} {w['gb']:7} GB  versions {w['versions']:5}  unique-perm {w['unique_permission_items']}")
        print("-> out/waves.json")
        return 0
    res = validate(rows, a.site, load(a.target), report)
    print(json.dumps(res, indent=2))
    return 0 if res["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
