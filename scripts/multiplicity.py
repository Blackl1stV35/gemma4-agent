"""Paired comparison of candidate variants vs v18 across experiments, with Holm correction and a pooled estimate.
Pairs are (task, repeat). McNemar exact test per experiment. Holm across experiments. Pooled estimate across experiments."""
import json, math, os, random
from collections import defaultdict
from math import comb

EXP = [("results_rep", "v25"), ("results_v26", "v26"), ("results_v27", "v27"), ("results_v28", "v28"), ("results_v30", "v30"), ("results_v29", "v29")]
BASE = "v18"

def episodes(d, variant):
    rows = json.load(open(os.path.join("kaggle_eval", d, "results.json"), encoding="utf8"))
    out = defaultdict(list)
    for x in rows:
        if x["variant"] == variant:
            out[x["id"]].append(1 if x.get("verified") else 0)
    return out

def mcnemar_exact(b, c):
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    p = sum(comb(n, i) for i in range(0, k + 1)) / (2 ** n) * 2
    return min(1.0, p)

def holm(pvals):
    order = sorted(range(len(pvals)), key=lambda i: pvals[i])
    m = len(pvals); adj = [0.0] * m; running = 0.0
    for rank, i in enumerate(order):
        running = max(running, min(1.0, (m - rank) * pvals[i]))
        adj[i] = running
    return adj

rows = []
for d, cand in EXP:
    if not os.path.exists(os.path.join("kaggle_eval", d, "results.json")):
        continue
    base_eps = episodes(d, BASE); cand_eps = episodes(d, cand)
    b = c = 0; n_cand = n_base = 0; cs = bs = 0
    for t in set(base_eps) & set(cand_eps):
        for i in range(min(len(base_eps[t]), len(cand_eps[t]))):
            y, x = cand_eps[t][i], base_eps[t][i]
            cs += y; bs += x; n_cand += 1; n_base += 1
            if y == 1 and x == 0: b += 1
            if y == 0 and x == 1: c += 1
    p = mcnemar_exact(b, c)
    rows.append(dict(exp=d, cand=cand, n=n_cand, cand_res=cs, base_res=bs, b=b, c=c, p=p, diff=(cs - bs) / max(1, n_cand)))

adj = holm([r["p"] for r in rows])
print("experiment | cand | n | cand | base | cand-base | discordant b/c | p (McNemar) | Holm p")
for r, a in zip(rows, adj):
    print(f'{r["exp"]} | {r["cand"]} | {r["n"]} | {r["cand_res"]} | {r["base_res"]} | {r["diff"]:+.3f} | {r["b"]}/{r["c"]} | {r["p"]:.3f} | {a:.3f}')

diffs = [r["diff"] for r in rows]
random.seed(0)
boot = sorted(sum(random.choice(diffs) for _ in diffs) / len(diffs) for _ in range(5000)) if diffs else [0, 0]
pooled = sum(diffs) / len(diffs) if diffs else 0
print(f"pooled mean difference across {len(rows)} experiments: {pooled:+.3f} (bootstrap 95% CI over experiments [{boot[125]:+.3f}, {boot[4874]:+.3f}])")
