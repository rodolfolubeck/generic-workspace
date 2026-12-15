#!/usr/bin/env sh
# ./ws <command> ...  — runs ws.py with Python 3.9+ (standard library only; nothing to download).
DIR="$(cd "$(dirname "$0")" && pwd)"
for py in python3 python; do
  if command -v "$py" >/dev/null 2>&1 && "$py" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)' 2>/dev/null; then
    exec "$py" "$DIR/ws.py" "$@"
  fi
done
echo "ws: Python 3.9+ not found." >&2
echo "ws: see docs/agent-init.md to build the workspace with your coding agent instead." >&2
exit 1
