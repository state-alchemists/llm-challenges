#!/usr/bin/env bash
# Stage the shared orders project into the trial workdir with the git history
# the seeded conversation shows. Sourced by a long-context challenge's setup.sh.
set -euo pipefail
SEED_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
export GIT_AUTHOR_NAME=Ana GIT_AUTHOR_EMAIL=ana@example.com
export GIT_COMMITTER_NAME=Ana GIT_COMMITTER_EMAIL=ana@example.com
cp -R "$SEED_DIR/project/." .
git init -q -b main
git config user.name Ana && git config user.email ana@example.com
git add -A && git commit -qm "Initial orders service"
git commit -q --allow-empty -m "Vendor slugkit 0.4.1"
git commit -q --allow-empty -m "Add KWD"
git commit -q --allow-empty -m "Round refunds to minor units"
