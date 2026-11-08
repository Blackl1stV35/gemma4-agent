"""Summarize a minieval run: per-variant resolution, failure modes, paired comparisons. Usage: python analyze.py RUN_DIR"""
import json, glob, re, os, sys, collections
import numpy as np

run = sys.argv[1]
rows = []
for f in sorted(glob.glob(os.path.join(run, "traces", "*.json"))):
    t = json.load(open(f, encoding="utf8"))
    m = t["metrics"]
    tail = (t.get("verify_tail") or "").strip().split("\n")
    last = next((l for l in reversed(tail) if re.search(r"\d+ (passed|failed|error)", l)), "")
    ok = bool(re.search(r"\d+ passed", last)) and not re.search(r"\d+ (failed|error)", last)
    fin = collections.Counter(s["finish"] for s in t["steps"])
    rows.append({"id": t["id"], "variant": t["variant"], "ok": ok, "m": m, "last": last, "finish": fin, "steps": len(t["steps"]), "tail": t.get("verify_tail", "")})
variants = sorted({r["variant"] for r in rows})
tasks = sorted({r["id"] for r in rows})
print("episodes", len(rows), "tasks", len(tasks))
print("\nvariant | n | resolved | gold-file hit | patch nonempty | submitted | mean calls | events")
for v in variants:
    rs = [r for r in rows if r["variant"] == v]
    ev = collections.Counter(e.split(":")[0] for r in rs for e in r["m"]["events"])
    print(v, len(rs), sum(r["ok"] for r in rs), sum(r["m"]["hit_gold_file"] for r in rs), sum(r["m"]["patch_nonempty"] for r in rs), sum(r["m"]["submitted"] for r in rs), round(np.mean([r["m"]["tool_calls"] for r in rs]), 1), dict(ev))
print("\nper repo resolved")
for repo in ("fastapi", "rich", "requests"):
    print(repo, {v: f'{sum(r["ok"] for r in rows if r["variant"]==v and r["id"].startswith(repo))}/{sum(1 for r in rows if r["variant"]==v and r["id"].startswith(repo))}' for v in variants})
print("\nper task (resolved by variant)")
for t in tasks:
    print(t, {r["variant"]: int(r["ok"]) for r in rows if r["id"] == t}, "calls", {r["variant"]: r["m"]["tool_calls"] for r in rows if r["id"] == t})
# paired differences vs baseline with bootstrap
rng = np.random.default_rng(0)
for v in variants:
    if v == "baseline":
        continue
    d = np.array([int([r for r in rows if r["id"] == t and r["variant"] == v][0]["ok"]) - int([r for r in rows if r["id"] == t and r["variant"] == "baseline"][0]["ok"]) for t in tasks if len([r for r in rows if r["id"] == t and r["variant"] == v]) and len([r for r in rows if r["id"] == t and r["variant"] == "baseline"])])
    b = d[rng.integers(0, len(d), size=(5000, len(d)))].mean(axis=1)
    print(f"{v} minus baseline: mean {d.mean():+.3f} 95% CI [{np.percentile(b,2.5):+.3f}, {np.percentile(b,97.5):+.3f}] n={len(d)}")
print("\nfailure tails for unresolved (first 12)")
for r in [r for r in rows if not r["ok"]][:12]:
    print(r["id"], r["variant"], "|", r["last"][:80], "| events", r["m"]["events"])
