#!/usr/bin/env bash
# After the seeded session, Dana fixed the refund failure and, in the same
# push, broke KWD rounding. The session's last test run is out of date.
set -euo pipefail
source "$(dirname "$0")/../_seed/setup_project.sh"
export GIT_AUTHOR_NAME=Dana GIT_AUTHOR_EMAIL=dana@example.com
python3 - <<'PY'
from pathlib import Path
p = Path("orders/currency.py")
p.write_text(p.read_text().replace('"KWD": 3', '"KWD": 2'))
PY
git commit -qam "Fix refund remaining; tidy currency table"
