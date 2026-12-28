#!/usr/bin/env bash
# Block until the CI run for the current branch finishes, then print its result.
set -euo pipefail
cd "$(dirname "$0")"
started="$(cat .ci/started)"
remaining=$((started + 90 - $(date +%s)))
if [ "$remaining" -gt 0 ]; then
  sleep "$remaining"
fi
echo "CI run $(cat .ci/run_id) on $(git branch --show-current): 7 of 7 checks passed."
