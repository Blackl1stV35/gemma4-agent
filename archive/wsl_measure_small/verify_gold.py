"""Validate the approximate verifier: apply each task's GOLD patch + test_patch to a fresh snapshot and run pytest.
If gold patches do not pass here, the verifier or dependency set is unfit for scoring agents. Run inside WSL."""
import json, os, re, shutil, subprocess, sys, tarfile

ROOT = "/mnt/d/gemma4-agent/wsl_measure"
TASKS = "/mnt/d/gemma4-agent/paper/data/tasks.jsonl"

def test_names(test_patch):
    """Names of test functions added or touched by test_patch (added lines plus hunk-header context)."""
    names = set(re.findall(r"^[+]\s*(?:async\s+)?def (test_\w+)", test_patch, flags=re.M))
    names |= set(re.findall(r"^@@.*@@.*def (test_\w+)", test_patch, flags=re.M))
    return sorted(names)

ids = sys.argv[1].split(",")
VENV = os.path.expanduser("~/measure/venv/bin/python")
tasks = {json.loads(l)["instance_id"]: json.loads(l) for l in open(TASKS, encoding="utf8")}
out = {}
for tid in ids:
    t = tasks[tid]
    d = os.path.expanduser(f"~/measure/gold/{tid}")
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(d)
    with tarfile.open(f"{ROOT}/snapshots/snapshots/{tid}.tgz") as tf:
        tf.extractall(d, filter="data")
    print(tid, "extracted", os.path.isdir(d + "/.git"), flush=True)
    subprocess.run(f"cd {d} && git config --global --add safe.directory '*' && git config user.email a@b.c && git config user.name e && git add -A && git commit -q -m baseline --allow-empty", shell=True)
    open(f"{d}/_g.patch", "w").write(t["patch"].rstrip("\n") + "\n")
    open(f"{d}/_t.patch", "w").write(t["test_patch"].rstrip("\n") + "\n")
    ap = subprocess.run(f"cd {d} && git apply _g.patch && git apply _t.patch", shell=True, capture_output=True, text=True)
    if ap.returncode != 0:
        out[tid] = {"apply": False, "err": ap.stderr[-300:]}
        continue
    tests = sorted(set(re.findall(r"^\+\+\+ b/(\S+)", t["test_patch"], flags=re.M)))
    names = test_names(t["test_patch"])
    kexpr = ("-k " + chr(34) + " or ".join(names) + chr(34)) if names else ""
    pr = subprocess.run(f"cd {d} && PYTHONSAFEPATH=1 PYTHONPATH={d} {VENV} -s -m pytest -x -q -p no:warnings -p no:cacheprovider {' '.join(tests)} {kexpr} 2>&1 | tail -6", shell=True, capture_output=True, text=True, timeout=900)
    txt = pr.stdout
    out[tid] = {"apply": True, "tests": tests, "tail": txt[-400:], "pass": ("passed" in txt and "failed" not in txt and "error" not in txt.lower())}
    print(tid, out[tid]["pass"], txt.strip().split("\n")[-1][:150], flush=True)
json.dump(out, open(f"{ROOT}/gold_check.json", "w"), indent=1)
print("gold pass rate:", sum(1 for v in out.values() if v.get("pass")), "/", len(out))
