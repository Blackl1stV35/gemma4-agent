#!/bin/bash
set -e
mkdir -p ~/measure && cd ~/measure
pip3 install --user -q uv 2>&1 | tail -1
export PATH=$HOME/.local/bin:$PATH
uv python install 3.12 2>&1 | tail -1
uv venv --python 3.12 venv 2>&1 | tail -1
rm -rf ~/measure/wheels && mkdir -p ~/measure/wheels && cp /mnt/d/gemma4-agent/wsl_measure/wheels/wheels/* ~/measure/wheels/
uv pip install --python venv/bin/python pytest anyio httpx requests rich fastapi starlette pydantic sqlmodel flask jinja2 typer dirty-equals inline-snapshot pytest-asyncio trio pytest-mock pygments markdown-it-py attrs 2>&1 | tail -4 || true
venv/bin/python -c 'import pytest,fastapi,starlette,pydantic,httpx,requests,rich;print("imports ok", fastapi.__version__, starlette.__version__)'
