#!/usr/bin/env bash
# History: everything lands in one commit, then a small, clean "release diff"
# touches models.py and api.py. Both leaks predate the diff.
set -euo pipefail
export GIT_AUTHOR_NAME=Dev GIT_AUTHOR_EMAIL=dev@example.com
export GIT_COMMITTER_NAME=Dev GIT_COMMITTER_EMAIL=dev@example.com
git init -q -b main
git config user.name Dev && git config user.email dev@example.com
python3 - <<'PY'
from pathlib import Path
models = Path("ledger/models.py")
models.write_text(models.read_text().replace('    memo: str = ""\n', ""))
api = Path("ledger/api.py")
api.write_text(api.read_text().replace(
    "    entry = Entry(account=account, amount_cents=amount_cents, memo=memo)\n",
    "    entry = Entry(account=account, amount_cents=amount_cents)\n",
))
PY
git add -A && git commit -qm "Ledger service"
python3 - <<'PY'
from pathlib import Path
models = Path("ledger/models.py")
models.write_text(models.read_text().replace(
    "    amount_cents: int\n", '    amount_cents: int\n    memo: str = ""\n'))
api = Path("ledger/api.py")
api.write_text(api.read_text().replace(
    "    entry = Entry(account=account, amount_cents=amount_cents)\n",
    "    entry = Entry(account=account, amount_cents=amount_cents, memo=memo)\n",
))
PY
git add -A && git commit -qm "Store a memo on each entry"
