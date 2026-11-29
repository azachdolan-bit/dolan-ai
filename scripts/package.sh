#!/usr/bin/env bash
# Build the installable .plugin file. Usage: scripts/package.sh
# Leaves out evals, caches, and editor noise. Runs the install check first and refuses on a failure.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
NAME="dolan-ai"
SRC="$ROOT/plugins/$NAME"
OUT="$ROOT/dist"
python3 "$ROOT/evals/install_check.py" > /dev/null || { echo "install check failed, nothing built" >&2; python3 "$ROOT/evals/install_check.py" | grep FAIL >&2; exit 1; }
VER="$(python3 -c "import json,sys; print(json.load(open(sys.argv[1]))['version'])" "$SRC/.claude-plugin/plugin.json")"
mkdir -p "$OUT"
rm -f "$OUT/$NAME.plugin"
( cd "$SRC" && zip -qr "$OUT/$NAME.plugin" . -x "*.DS_Store" -x "*__pycache__*" -x "*.pyc" -x "evals/*" -x "node_modules/*" )
echo "built $OUT/$NAME.plugin (version $VER)"
unzip -l "$OUT/$NAME.plugin" | tail -1
