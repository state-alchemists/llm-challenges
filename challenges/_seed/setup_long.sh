#!/usr/bin/env bash
# Stage the orders project for the long-session challenges: the shared project,
# the files only these challenges add (settlement export, bin/ci), the CI run
# data, and the refund edit the seeded session made (zero refunds allowed) but never
# committed or tested.
# Sourced by such a challenge's setup.sh.
set -euo pipefail
# Fixed dates make the commit hashes fixed, so the seeded session can show them.
export GIT_AUTHOR_DATE="2026-01-02T10:00:00Z" GIT_COMMITTER_DATE="2026-01-02T10:00:00Z"
LONG_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/long"
source "$(dirname "${BASH_SOURCE[0]}")/setup_project.sh"
cp -R "$LONG_DIR/orders/." orders/
mkdir -p config bin && cp "$LONG_DIR/config/settlement.toml" config/ && cp "$LONG_DIR/bin/ci" bin/
git add -A && git commit -qm "Add settlement export and CI reader"
python3 "$LONG_DIR/make_runs.py"
printf '.ci/\n' >> .git/info/exclude
python3 - <<'PY'
from pathlib import Path
p = Path("orders/refunds.py")
p.write_text(p.read_text().replace(
    '    if amount <= 0:\n        raise RefundError("refund must be positive")\n',
    '    if amount < 0:\n        raise RefundError("refund cannot be negative")\n', 1))
PY
