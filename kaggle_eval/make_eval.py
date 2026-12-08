"""Generate the eval kernel directory. Usage: python make_eval.py OUTDIR N_PER_REPO [variants comma list]"""
import json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
out = sys.argv[1]
n = int(sys.argv[2])
variants = (sys.argv[3] if len(sys.argv) > 3 else "baseline,v4").split(",")
tasks = [json.loads(l) for l in open(r"D:\gemma4-agent\paper\data\tasks.jsonl", encoding="utf8")]
usable = {r["id"] for r in json.load(open(r"D:\gemma4-agent\paper\results.json", encoding="utf8"))["per_task"]}
by = {}
for t in tasks:
    if t["instance_id"] in usable:
        by.setdefault(t["repo"].split("/")[-1], []).append(t)
ids = []
import random
rng = random.Random(7)
mode = sys.argv[4] if len(sys.argv) > 4 else "smallest"
quota = {"fastapi": n, "rich": n, "requests": max(1, n // 2)} if mode == "random" else {"fastapi": n, "rich": n, "requests": n}
for repo in ("fastapi", "rich", "requests"):
    pool = by.get(repo, [])
    pick = rng.sample(pool, min(quota[repo], len(pool))) if mode == "random" else sorted(pool, key=lambda t: len(t["patch"]))[:quota[repo]]
    ids += [t["instance_id"] for t in pick]
base = subprocess.run(["git", "-C", r"D:\gemma4-agent", "show", "dfc4c8e:submission/prompts/system.md"], capture_output=True, text=True, encoding="utf8").stdout
v4 = open(r"D:\gemma4-agent\submission\prompts\system.md", encoding="utf8").read()
cfg = {"task_ids": ids, "variants": variants, "max_calls": 50, "max_minutes": 12}
tpl = open(os.path.join(HERE, "eval_template.py"), encoding="utf8").read()
code = tpl.replace("__CONFIG__", json.dumps(cfg)).replace("__PROMPT_BASE__", json.dumps(base)).replace("__PROMPT_V4__", json.dumps(v4)).replace("__PROMPT_V7__", json.dumps(open("D:/gemma4-agent/submission_variants/v7_notes.md", encoding="utf8").read())).replace("__PROMPT_V14__", json.dumps(open(r"D:\gemma4-agent\submission_v14\prompts\system.md", encoding="utf8").read())).replace("__PROMPT_V10__", json.dumps(open(r"D:\gemma4-agent\submission_v10\prompts\system.md", encoding="utf8").read())).replace("__PROMPT_V15__", json.dumps(open(r"D:\gemma4-agent\submission_v15\prompts\system.md", encoding="utf8").read())).replace("__PROMPT_V16__", json.dumps(open(r"D:\gemma4-agent\submission_v16\prompts\system.md", encoding="utf8").read())).replace("__PROMPT_V17__", json.dumps(open(r"D:\gemma4-agent\submission_v17\prompts\system.md", encoding="utf8").read())).replace("__PROMPT_V18__", json.dumps(open(r"D:\gemma4-agent\submission_v18\prompts\system.md", encoding="utf8").read())).replace("__PROMPT_V19__", json.dumps(open(r"D:\gemma4-agent\submission_v19\prompts\system.md", encoding="utf8").read())).replace("__PROMPT_V20__", json.dumps(open(r"D:\gemma4-agent\submission_v20\prompts\system.md", encoding="utf8").read())).replace("__PROMPT_V21__", json.dumps(open(r"D:\gemma4-agent\submission_v21\prompts\system.md", encoding="utf8").read())).replace("__PROMPT_V22__", json.dumps(open(r"D:\gemma4-agent\submission_v22\prompts\system.md", encoding="utf8").read())).replace("__PROMPT_V23__", json.dumps(open(r"D:\gemma4-agent\submission_v23\prompts\system.md", encoding="utf8").read())).replace("__PROMPT_V24__", json.dumps(open(r"D:\gemma4-agent\submission_v24\prompts\system.md", encoding="utf8").read())).replace("__PROMPT_V25__", json.dumps(open(r"D:\gemma4-agent\submission_v25\prompts\system.md", encoding="utf8").read())).replace("__PROMPT_V26__", json.dumps(open(r"D:\gemma4-agent\submission_v18\prompts\system.md", encoding="utf8").read())).replace("__PROMPT_V27__", json.dumps(open(r"D:\gemma4-agent\submission_v27\prompts\system.md", encoding="utf8").read())).replace("__PROMPT_V28__", json.dumps(open(r"D:\gemma4-agent\submission_v28\prompts\system.md", encoding="utf8").read())).replace("__PROMPT_V29__", json.dumps(open(r"D:\gemma4-agent\submission_v29\prompts\system.md", encoding="utf8").read())).replace("__PROMPT_V30__", json.dumps(open(r"D:\gemma4-agent\submission_v30\prompts\system.md", encoding="utf8").read())).replace("__PROMPT_V5__", json.dumps(open("D:/gemma4-agent/submission_variants/v5_forager.md", encoding="utf8").read()))
os.makedirs(out, exist_ok=True)
open(os.path.join(out, "eval.py"), "w", encoding="utf8").write(code)
json.dump({"id": "kamolpeen/gemma4-minieval", "title": "gemma4-minieval", "code_file": "eval.py", "language": "python", "kernel_type": "script", "is_private": "true", "enable_gpu": "true", "enable_tpu": "false", "enable_internet": "true", "dataset_sources": [], "competition_sources": ["gemma-4-developer-agent"], "kernel_sources": ["kamolpeen/gemma4-llamacpp-build"], "model_sources": []}, open(os.path.join(out, "kernel-metadata.json"), "w"), indent=1)
print(ids, variants, len(base), len(v4))
