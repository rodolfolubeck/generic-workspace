#!/usr/bin/env sh
# Thin wrapper: ./ws <command> ...
DIR="$(cd "$(dirname "$0")" && pwd)"
if command -v python3 >/dev/null 2>&1; then exec python3 "$DIR/ws.py" "$@"; fi
exec python "$DIR/ws.py" "$@"
