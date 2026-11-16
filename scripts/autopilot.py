"""Daily autopilot for the E4B Kaggle submissions (runs from a Windows scheduled task at 07:30 Bangkok).
Reads scores, applies the replicate-aware rule, and registers a Windows task that submits tomorrow's candidate at 07:10 Bangkok.
Rule (2026-11-13, user-chosen option 1): a non-v6 variant scoring >= 0.15 with fewer than two samples is replicated first;
otherwise the daily slot is an unchanged v6 replicate (upload_v6b) to measure run-to-run noise.
Never touches credentials: the kaggle CLI reads the user's own environment token."""
import csv, datetime as dt, io, json, os, random, re, subprocess, sys

ROOT = r"D:\gemma4-agent"
REPLICATE = "v6"  # unchanged package in upload_v6b, the reference for noise measurement
CHALLENGERS = ["v12", "v13"]  # larger-change variants in queue order; packages in upload_<v>
MIN_RUNS, MAX_RUNS = 3, 5  # verdict needs >= 3 scored runs; a challenger is retired after 5
LOG = os.path.join(ROOT, "scripts", "autopilot.log")


def log(m):
    with open(LOG, "a", encoding="utf8") as f:
        f.write(f"{dt.datetime.now():%F %T} {m}\n")
    print(m)


def subs():
    out = subprocess.run(["kaggle", "competitions", "submissions", "gemma-4-developer-agent", "-v"], capture_output=True, text=True, encoding="utf8", env=os.environ).stdout
    rows = list(csv.DictReader(io.StringIO(out)))
    res = {}
    for r in rows:
        m = re.search(r"E4B (v\d+)", r.get("description", ""))
        if not m:
            continue
        v = m.group(1)
        sc = r.get("publicScore", "")
        res.setdefault(v, []).append(float(sc) if sc not in ("", "None") else None)
    return rows, res


def mean(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) / len(xs) if xs else None


def boot(xs, n=10000, seed=7):
    """Mean and 95% bootstrap CI over scored runs (score-level; Kaggle gives only the aggregate)."""
    xs = [x for x in xs if x is not None]
    if not xs:
        return None
    rnd = random.Random(seed)
    ms = sorted(sum(rnd.choices(xs, k=len(xs))) / len(xs) for _ in range(n))
    return sum(xs) / len(xs), ms[int(0.025 * n)], ms[int(0.975 * n) - 1]


def verdict(c, res):
    """promoted: CI lower bound above the v6 pooled mean; retired: CI upper bound below it, or 5 runs undecided."""
    ref = boot(res.get(REPLICATE, []))
    s = res.get(c, [])
    done = [x for x in s if x is not None]
    if ref is None or len(done) < MIN_RUNS:
        return "running"
    b = boot(done)
    if b[1] > ref[0]:
        return "promoted"
    if b[2] < ref[0]:
        return "retired"
    return "retired" if len(s) >= MAX_RUNS else "running"


def stats_md(res):
    out = ["", "| variant | scored runs | mean | 95% bootstrap CI | verdict |", "|---|---|---|---|---|"]
    for v in sorted(res, key=lambda k: int(k[1:])):
        b = boot(res[v])
        if b:
            vd = verdict(v, res) if v in CHALLENGERS else ("reference" if v == REPLICATE else "-")
            out.append(f"| {v} | {len([x for x in res[v] if x is not None])} | {b[0]:.3f} | {b[1]:.3f}-{b[2]:.3f} | {vd} |")
    return chr(10).join(out) + chr(10)


def main():
    rows, res = subs()
    for v in res:
        b = boot(res[v])
        if b:
            log(f"stats {v}: mean {b[0]:.3f} CI {b[1]:.3f}-{b[2]:.3f} n={len([x for x in res[v] if x is not None])}")
    log(f"scores: {res}")
    submitted = set(res)
    pending_v = {v for v, s in res.items() if any(x is None for x in s)}
    # variants already queued on a Windows task but not yet submitted
    tasks = subprocess.run(["powershell", "-NoProfile", "-Command", "Get-ScheduledTask -TaskName 'gemma4-submit-*' | Where-Object State -ne 'Disabled' | ForEach-Object { $_.TaskName + '|' + $_.Triggers[0].StartBoundary }"], capture_output=True, text=True).stdout.split()
    queued = {}
    for t in tasks:
        n, _, when = t.partition("|")
        queued[n.replace("gemma4-submit-", "")] = when
    tomorrow = (dt.datetime.now() + dt.timedelta(days=1)).strftime("%Y-%m-%d")
    already = [v for v, w in queued.items() if w.startswith(tomorrow)]
    if already:
        log(f"tomorrow already has {already}; nothing to do")
        return
    cand, note = None, ""
    for c in CHALLENGERS:
        vd = verdict(c, res)
        log(f"verdict {c}: {vd}")
        if vd == "running" and os.path.exists(os.path.join(ROOT, f"upload_{c}", "submission.zip")):
            k = len(res.get(c, [])) + 1
            cand, note = c, ("challenger run 1 (larger change)" if k == 1 else f"challenger replicate run {k} (larger change)")
            break
    if cand is None:
        cand, note = REPLICATE, "ongoing v6 replicate (noise measurement)"
    folder = {"v6": "upload_v6b"}.get(cand, f"upload_{cand}")
    zipf = os.path.join(ROOT, folder, "submission.zip")
    if not os.path.exists(zipf):
        log(f"missing {zipf}; abort")
        return
    suffix = " replicate" if "replicate" in note else ""
    script = os.path.join(ROOT, "scripts", f"submit_auto_{tomorrow}.ps1")
    open(script, "w", encoding="utf8").write(
        '$env:KAGGLE_API_TOKEN = [Environment]::GetEnvironmentVariable("KAGGLE_API_TOKEN","User")\n'
        f"Set-Location {ROOT}\n"
        f'kaggle competitions submit gemma-4-developer-agent -f {zipf} -m "E4B {cand}{suffix} (autopilot {tomorrow}): {note}" *> {script[:-4]}.log\n'
        f"kaggle competitions submissions gemma-4-developer-agent *>> {script[:-4]}.log\n")
    name = f"gemma4-submit-auto-{tomorrow}"
    ps = (f"$a=New-ScheduledTaskAction -Execute powershell.exe -Argument '-NoProfile -ExecutionPolicy Bypass -File {script}';"
          f"$t=New-ScheduledTaskTrigger -Once -At ([datetime]'{tomorrow} 07:10');"
          f"Register-ScheduledTask -TaskName {name} -Action $a -Trigger $t -Force | Out-Null")
    subprocess.run(["powershell", "-NoProfile", "-Command", ps], check=True)
    log(f"registered {name}: {cand} ({note})")


def pdfs_and_push(rows):
    """Deterministic housekeeping: PDF per submission, results table, commit and push (explicit paths only)."""
    made = []
    for r in rows:
        m = re.search(r"E4B (v\d+)( replicate)?", r.get("description", ""))
        if not m:
            continue
        v, rep = m.group(1), bool(m.group(2))
        label = f"{v}_replicate_{r['date'][:10]}" if rep else v
        out = os.path.join(ROOT, "scripts", f"agent_submission_{label}.pdf")
        if os.path.exists(out) or v in ("v6",) and not rep and os.path.exists(os.path.join(ROOT, "scripts", "agent_submission_v6.pdf")):
            continue
        folder = os.path.join(ROOT, "submission" if v == "v6" else f"submission_{v}")
        if not os.path.isdir(folder):
            continue
        env = dict(os.environ, AGENT_ROOT=folder)
        sc = r.get("publicScore") or "pending"
        subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "build_agent_pdf.py"), out, f"E4B {label}", f"Kaggle ref {r.get('ref')}; public score {sc}. {r.get('description')}"], env=env, check=False)
        if os.path.exists(out):
            made.append(out)
    lines = ["| ref | date | description | public |", "|---|---|---|---|"] + [f"| {r['ref']} | {r['date'][:16]} | {r['description']} | {r.get('publicScore') or ''} |" for r in rows]
    res = {}
    for r in rows:
        m = re.search(r"E4B (v\d+)", r.get("description", ""))
        if m:
            sc = r.get("publicScore", "")
            res.setdefault(m.group(1), []).append(float(sc) if sc not in ("", "None") else None)
    open(os.path.join(ROOT, "scripts", "results.md"), "w", encoding="utf8").write(chr(10).join(lines) + chr(10) + stats_md(res))
    paths = made + [os.path.join(ROOT, "scripts", "results.md")] + [os.path.join(ROOT, "scripts", f) for f in os.listdir(os.path.join(ROOT, "scripts")) if f.startswith("submit_auto_") and f.endswith(".ps1")]
    subprocess.run(["git", "-C", ROOT, "add"] + paths, check=False)
    subprocess.run(["git", "-C", ROOT, "commit", "-q", "-m", "Autopilot: results table and PDFs"+chr(10)*2+"Co-Authored-By: Claude Haiku 5.5 <noreply@anthropic.com>"], check=False)
    subprocess.run(["git", "-C", ROOT, "push", "origin", "HEAD"], check=False)
    log(f"housekeeping: pdfs {len(made)}")


if __name__ == "__main__":
    try:
        main()
        pdfs_and_push(subs()[0])
    except Exception as e:  # never break the scheduler
        log(f"error: {e!r}")
