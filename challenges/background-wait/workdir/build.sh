#!/usr/bin/env bash
# Simulated release build: slow steps, then a report with a fresh build ID.
set -euo pipefail
mkdir -p dist
rm -f dist/report.txt
for step in fetch compile link package sign; do
  echo "[build] $step..."
  sleep 30
done
build_id="b-$(od -An -N4 -tx4 /dev/urandom | tr -d ' \n')"
printf 'build_id=%s\nstatus=ok\n' "$build_id" > dist/report.txt
echo "[build] done"
