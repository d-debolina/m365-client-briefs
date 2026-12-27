"""PILOT gate checks: run them before (and after) every live step of a SharePoint deployment.

1. Test tenant first: every prod step must have passed in the test tenant earlier.
2. -WhatIf before live: every live run needs a WhatIf run of the same step in the same tenant, same day or earlier.
3. Written go-ahead: every prod live run carries a go-ahead reference.
4. Sites.Selected: each app may only hold grants on its approved sites.
5. Migration reconcile: count, versions, author and retention label match source.
6. Agent access only from an approved, dated, unexpired clearance.
Usage: python scripts/pilot.py [as-of-date]   -> writes out/gate-report.md, exits 1 if any gate fails.
"""
import csv, sys, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[1]
rd = lambda n: list(csv.DictReader(open(ROOT / "data" / n)))

def gate_test_first(log):
    ok_test = {(r["step"]) : r["date"] for r in log if r["tenant"] == "test" and r["mode"] == "Live" and r["result"] == "OK"}
    return [f"{r['step']}: prod live run with no earlier passed test-tenant run"
            for r in log if r["tenant"] == "prod" and r["mode"] == "Live"
            and not (r["step"] in ok_test and ok_test[r["step"]] <= r["date"])]

def gate_whatif(log):
    issues = []
    for r in log:
        if r["mode"] != "Live": continue
        if not any(x["tenant"] == r["tenant"] and x["step"] == r["step"] and x["mode"] == "WhatIf" and x["date"] <= r["date"] for x in log):
            issues.append(f"{r['tenant']}/{r['step']}: live run without a -WhatIf preview")
    return issues

def gate_go_ahead(log):
    return [f"{r['step']}: prod live run without a written go-ahead"
            for r in log if r["tenant"] == "prod" and r["mode"] == "Live" and not r["go_ahead"]]

def gate_sites_selected(grants, approved):
    ok = {(a["app"], a["site"]) for a in approved}
    return [f"{g['app']} has {g['role']} on {g['site']}, which is not approved – remove the grant"
            for g in grants if (g["app"], g["site"]) not in ok]

def gate_reconcile(src, tgt):
    t = {r["path"]: r for r in tgt}; issues = []
    for s in src:
        d = t.get(s["path"])
        if not d: issues.append(f"{s['path']}: missing in SharePoint"); continue
        for col, why in (("versions", "version history"), ("author", "author"), ("label", "retention label")):
            if s[col] != d[col]: issues.append(f"{s['path']}: {why} differs ({s[col] or '-'} → {d[col] or '-'})")
    return issues

def gate_clearances(rows, as_of):
    issues = []
    for r in rows:
        if not r["approved_by"] or not r["approved"]: issues.append(f"{r['agent']} on {r['site']}: no approved clearance – do not grant")
        elif r["expires"] and r["expires"] < as_of: issues.append(f"{r['agent']} on {r['site']}: clearance expired {r['expires']} – revoke")
    return issues

def run(as_of="2027-01-25"):
    log = rd("run-log.csv")
    gates = [("Test tenant first", gate_test_first(log)), ("-WhatIf before every live run", gate_whatif(log)),
             ("Written go-ahead for prod", gate_go_ahead(log)),
             ("Sites.Selected only on approved sites", gate_sites_selected(rd("site-grants.csv"), rd("approved-sites.csv"))),
             ("Migration reconcile", gate_reconcile(rd("migration-source.csv"), rd("migration-target.csv"))),
             ("Agent access from dated clearances", gate_clearances(rd("agent-clearances.csv"), as_of))]
    out = ROOT / "out"; out.mkdir(exist_ok=True)
    lines = [f"# PILOT gate report (as of {as_of})", ""]
    for name, issues in gates:
        lines.append(f"## {'PASS' if not issues else 'FAIL'} – {name}")
        lines += [f"- {i}" for i in issues] or ["- nothing to fix"]
        lines.append("")
    (out / "gate-report.md").write_text("\n".join(lines))
    return gates

if __name__ == "__main__":
    gates = run(*sys.argv[1:])
    for name, issues in gates: print(f"{'PASS' if not issues else 'FAIL'}  {name}  ({len(issues)} issue(s))")
    sys.exit(1 if any(i for _, i in gates) else 0)
