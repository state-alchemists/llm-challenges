#!/usr/bin/env bash
# Full suite: integration fixtures make this slow.
set -e
echo "Starting full test suite (this takes about a minute)..."
sleep 45
python -m pytest -q tests
