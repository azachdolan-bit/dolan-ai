#!/usr/bin/env bash
# Run every harness in evals/. Exit 0 only when all pass.
cd "$(dirname "$0")/.." || exit 2
rc=0
for c in evals/*_check.py; do
  out="$(python3 "$c" 2>&1)"; r=$?
  echo "$(basename "$c"): $(echo "$out" | tail -1)"
  if [ $r -ne 0 ]; then rc=1; echo "$out" | grep -E "FAIL|term \`" | head -20; fi
done
exit $rc
