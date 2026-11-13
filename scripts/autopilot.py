"""Daily autopilot for the E4B Kaggle submissions (runs from a Windows scheduled task at 07:30 Bangkok).
Reads scores, applies the replicate-aware rule, and registers a Windows task that submits tomorrow's candidate at 07:10 Bangkok.
Rule: a variant scoring >= 0.15 and not yet replicated is replicated first; otherwise the next unsubmitted variant in QUEUE;
when the queue is empty, replicate the variant with the best mean score so far (excluding variants scoring <= 0.03 once).
Never touches credentials: the kaggle CLI reads the user's own environment token."""
import csv, datetime as dt, io, json, os, re, subprocess, sys

ROOT = r"D:\gemma4-agent"
QUEUE = ["v9", "v10", "v11"]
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


def main():
    rows, res = subs()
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
    for v, s in res.items():
        if v not in ("v6",) and mean(s) is not None and mean(s) >= 0.15 and len([x for x in s if x is not None]) < 2:
            cand, note = v, "replicate (score >= 0.15)"
            break
    if cand is None:
        for v in QUEUE:
            if v not in submitted and v not in queued:
                cand, note = v, "next in queue"
                break
    if cand is None:
        done = {v: mean(s) for v, s in res.items() if mean(s) is not None}
        if not done:
            log("no scored variants; skip")
            return
        cand = max(done, key=lambda v: (done[v], -len(res[v])))
        note = f"replicate best mean ({done[cand]:.3f})"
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
        label = f"{v}_replicate" if rep else v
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
    open(os.path.join(ROOT, "scripts", "results.md"), "w", encoding="utf8").write(chr(10).join(lines) + chr(10))
    paths = made + [os.path.join(ROOT, "scripts", "results.md")] + [os.path.join(ROOT, "scripts", f) for f in os.listdir(os.path.join(ROOT, "scripts")) if f.startswith("submit_auto_") and f.endswith(".ps1")]
    subprocess.run(["git", "-C", ROOT, "add"] + paths, check=False)
    subprocess.run(["git", "-C", ROOT, "commit", "-q", "-m", "Autopilot: results table and PDFs"+chr(10)*2+"Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>"], check=False)
    subprocess.run(["git", "-C", ROOT, "push", "origin", "HEAD"], check=False)
    log(f"housekeeping: pdfs {len(made)}")


if __name__ == "__main__":
    try:
        main()
        pdfs_and_push(subs()[0])
    except Exception as e:  # never break the scheduler
        log(f"error: {e!r}")
