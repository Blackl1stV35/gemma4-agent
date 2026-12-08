"""Fail if any critical project file is all 0xFF (seen after an unsafe USB eject) or missing a required placeholder."""
import glob, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
bad = []
for f in glob.glob("kaggle_eval/*.py") + glob.glob("submission_v*/prompts/system.md") + glob.glob("submission_v*/*.yaml") + glob.glob("submission_v*/sub_agents/*.yaml"):
    b = open(f, "rb").read()
    if not b or b[:4] == b"\xff\xff\xff\xff":
        bad.append(f)
for d in sorted(glob.glob("submission_v[0-9]*")):
    if os.path.isdir(d) and not os.path.exists(d + "/prompts/system.md"):
        bad.append(d + " (missing prompts/system.md)")
for f in ["kaggle_eval/eval_template.py", "kaggle_eval/make_eval.py"]:
    if f not in bad and b"__PROMPT_V23__" not in open(f, "rb").read():
        bad.append(f + " (missing v23 placeholder)")
print("BAD:", bad if bad else "none")
sys.exit(1 if bad else 0)
