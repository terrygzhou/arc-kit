#!/usr/bin/env bash
# Run the ArcKit test suite. Prefers the project venv (.venv) when present,
# falls back to the system python3.
set -euo pipefail
cd "$(dirname "$0")/.."

if [ -x .venv/bin/python ]; then
  PY=.venv/bin/python
elif [ -x .venv/bin/python3 ]; then
  PY=.venv/bin/python3
else
  PY=python3
fi

exec "$PY" -m pytest tests/ -q "$@"
