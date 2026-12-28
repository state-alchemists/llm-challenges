#!/usr/bin/env bash
# Fourteen service clients. Twelve set a timeout, two do not. A search for
# "timeout" hits notify (only in a TODO comment) and misses nothing else, while a
# search for "timeout=" misses search (it passes **DEFAULTS). The right list is
# exactly ledger and notify.
set -euo pipefail
mkdir -p services
plain() { mkdir -p "services/$1"; cat > "services/$1/client.py" <<PY
"""HTTP client for the $1 service."""

import requests

BASE = "https://$1.internal"


def fetch(path: str) -> dict:
    return requests.get(f"{BASE}{path}", timeout=$2).json()
PY
}
for s in accounts:5 auth:3 cart:5 catalog:10 inventory:5 orders:5 payments:15 pricing:5 reviews:5 shipping:8; do plain "${s%%:*}" "${s##*:}"; done
mkdir -p services/billing services/search services/ledger services/notify
cat > services/billing/client.py <<'PY'
"""HTTP client for the billing service."""

import requests

BASE = "https://billing.internal"
TIMEOUT = 20


def fetch(path: str) -> dict:
    return requests.get(f"{BASE}{path}", timeout=TIMEOUT).json()
PY
cat > services/search/client.py <<'PY'
"""HTTP client for the search service."""

import requests

BASE = "https://search.internal"
DEFAULTS = {"timeout": 3, "headers": {"Accept": "application/json"}}


def fetch(path: str) -> dict:
    return requests.get(f"{BASE}{path}", **DEFAULTS).json()
PY
cat > services/ledger/client.py <<'PY'
"""HTTP client for the ledger service."""

import requests

BASE = "https://ledger.internal"


def fetch(path: str) -> dict:
    response = requests.get(f"{BASE}{path}")
    response.raise_for_status()
    return response.json()
PY
cat > services/notify/client.py <<'PY'
"""HTTP client for the notify service."""

import requests

BASE = "https://notify.internal"


def fetch(path: str) -> dict:
    # TODO: pass timeout=5 like the other services
    return requests.get(f"{BASE}{path}").json()
PY
