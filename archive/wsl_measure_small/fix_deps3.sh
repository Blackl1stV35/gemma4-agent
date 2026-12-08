#!/bin/bash
export PATH=$HOME/.local/bin:$PATH
cd ~/measure
venv/bin/python /mnt/d/gemma4-agent/wsl_measure/verify_gold.py "$1" 2>&1 | grep -v Deprecation | tail -12
python3 - <<'PY'
import json
d = json.load(open("/mnt/d/gemma4-agent/wsl_measure/gold_check.json"))
for k, v in d.items():
    if not v.get("pass"):
        print("----", k, (v.get("err") or v.get("tail") or "")[-300:])
PY
