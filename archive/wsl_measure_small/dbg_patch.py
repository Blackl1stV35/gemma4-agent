import json, os, subprocess
tasks = {json.loads(l)["instance_id"]: json.loads(l) for l in open("/mnt/d/gemma4-agent/paper/data/tasks.jsonl", encoding="utf8")}
t = tasks["requests_6589"]
p = t["patch"]
print("ends with newline:", p.endswith("\n"), "has CR:", "\r" in p, "len", len(p))
print(repr(p[:420]))
d = os.path.expanduser("~/measure/gold/requests_6589")
for name, txt in [("raw", p), ("nl", p if p.endswith("\n") else p + "\n")]:
    open(f"{d}/_x.patch", "w", newline="").write(txt)
    for flags in ("", "--recount", "--ignore-whitespace"):
        r = subprocess.run(f"cd {d} && git apply --check {flags} _x.patch", shell=True, capture_output=True, text=True)
        print(name, repr(flags), r.returncode, r.stderr.strip()[:120])
r = subprocess.run(f"cd {d} && patch -p1 --dry-run < _x.patch", shell=True, capture_output=True, text=True)
print("patch -p1:", r.returncode, (r.stdout + r.stderr)[:200])
