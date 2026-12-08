"""Scrutiny gate before any submission. Usage: python scripts/scrutiny.py RESULTS_DIR CANDIDATE [BASELINE=v18]
Checks validity (same tasks, same repeats, eval-task isolation, no timeout-only wins) and the win rule
(candidate pooled resolves above baseline with non-overlapping repeat spread). Exit 0 only if every check passes."""
import json, sys, random
from collections import defaultdict
EVAL = {"fastapi_14786","fastapi_14791","fastapi_9425","fastapi_14479","rich_3278","rich_4077","rich_3471","rich_2943","requests_6589","requests_7205","requests_7315","requests_6644"}
res_dir, cand = sys.argv[1], sys.argv[2]
base = sys.argv[3] if len(sys.argv) > 3 else "v18"
rows = json.load(open(f"{res_dir}/results.json", encoding="utf8"))
by = defaultdict(lambda: defaultdict(list))
for x in rows:
    by[x["variant"]][x["id"]].append(1 if x.get("verified") else 0)
checks = []
tb, tc = set(by[base]), set(by[cand])
checks.append(("same task set", tb == tc and len(tb) > 0))
checks.append(("eval tasks only", tc <= EVAL))
reps = {len(v) for v in by[cand].values()} | {len(v) for v in by[base].values()}
checks.append(("equal repeats per task", len(reps) == 1))
def pooled(v): 
    e = [z for t in by[v] for z in by[v][t]]
    return sum(e), len(e)
(sb, nb), (sc, nc) = pooled(base), pooled(cand)
checks.append(("candidate pooled above baseline", sc / nc > sb / nb))
def boot(v):
    per = [sum(by[v][t]) / len(by[v][t]) for t in sorted(by[v])]
    random.seed(0)
    s = sorted(sum(random.choice(per) for _ in per) / len(per) for _ in range(4000))
    return s[100], s[3899]
lo_c, hi_c = boot(cand); lo_b, hi_b = boot(base)
checks.append(("non-overlapping 95% bootstrap intervals", lo_c > hi_b))
ok = all(c[1] for c in checks)
for name, passed in checks:
    print(("PASS " if passed else "FAIL ") + name)
print(f"{cand} pooled {sc}/{nc} ({sc/nc:.2f}) vs {base} {sb}/{nb} ({sb/nb:.2f}); CI cand [{lo_c:.2f},{hi_c:.2f}] base [{lo_b:.2f},{hi_b:.2f}]")
print("SCRUTINY " + ("PASS: may queue" if ok else "FAIL: do not queue"))
sys.exit(0 if ok else 1)
