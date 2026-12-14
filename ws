#!/usr/bin/env sh
# ./ws <command> ...  — uses Python 3.9+ when present, otherwise the standalone binary in bin/.
DIR="$(cd "$(dirname "$0")" && pwd)"
for py in python3 python; do
  if command -v "$py" >/dev/null 2>&1 && "$py" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)' 2>/dev/null; then
    exec "$py" "$DIR/ws.py" "$@"
  fi
done
case "$(uname -s)-$(uname -m)" in
  Linux-x86_64)                BIN="$DIR/bin/ws-linux-x64" ;;
  Darwin-arm64)                BIN="$DIR/bin/ws-macos-arm64" ;;
  MINGW*|MSYS*|CYGWIN*)        BIN="$DIR/bin/ws.exe" ;;
  *)                           BIN="" ;;
esac
if [ -n "$BIN" ] && [ -f "$BIN" ]; then
  [ -x "$BIN" ] || chmod +x "$BIN" 2>/dev/null
  WS_ROOT="$DIR" exec "$BIN" "$@"
fi
echo "ws: no Python 3.9+ and no prebuilt binary for $(uname -s)-$(uname -m) in bin/." >&2
echo "ws: see docs/agent-init.md to build the workspace with your coding agent instead." >&2
exit 1
