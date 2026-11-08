#!/bin/bash
export PATH=$HOME/.local/bin:$PATH
cd ~/measure
if ! venv/bin/python -c "import pytest, fastapi, rich, requests" 2>/dev/null; then
  echo "(re)installing deps"
  uv venv --python 3.12 venv 2>&1 | tail -1
  uv pip install --python venv/bin/python pytest anyio httpx requests rich fastapi starlette pydantic sqlmodel flask jinja2 typer dirty-equals inline-snapshot pytest-asyncio trio pytest-mock pygments markdown-it-py attrs 2>&1 | tail -2
fi
venv/bin/python -c "import pytest, fastapi, rich, requests; print('deps ok')"
venv/bin/python /mnt/d/gemma4-agent/wsl_measure/verify_gold.py "$1" 2>&1 | grep -v Deprecation | tail -20
