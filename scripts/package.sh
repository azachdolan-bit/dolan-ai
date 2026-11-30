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
if command -v zip > /dev/null; then
  ( cd "$SRC" && zip -qr "$OUT/$NAME.plugin" . -x "*.DS_Store" -x "*__pycache__*" -x "*.pyc" -x "evals/*" -x "node_modules/*" )
else
  # No zip (Git Bash on Windows): the same exclusions in Python, run from the plugin folder with relative paths.
  ( cd "$SRC" && python3 - "../../dist/$NAME.plugin" <<'PY'
import os, sys, zipfile
with zipfile.ZipFile(sys.argv[1], "w", zipfile.ZIP_DEFLATED) as z:
    for dp, dn, fn in os.walk("."):
        dn[:] = sorted(d for d in dn if d not in {"__pycache__", "node_modules"} and not (dp == "." and d == "evals"))
        for f in sorted(fn):
            if f == ".DS_Store" or f.endswith(".pyc"):
                continue
            p = os.path.join(dp, f)
            z.write(p, os.path.relpath(p, ".").replace(os.sep, "/"))
PY
  )
fi
echo "built $OUT/$NAME.plugin (version $VER)"
unzip -l "$OUT/$NAME.plugin" | tail -1
