#!/bin/bash
export PATH=$HOME/.local/bin:$PATH
cd ~/measure
echo "site-packages count: $(ls venv/lib/python3.12/site-packages | wc -l)"
uv pip list --python venv/bin/python 2>&1 | head -8
venv/bin/python -c "import pytest; print('pytest', pytest.__version__)" 2>&1 | tail -1
