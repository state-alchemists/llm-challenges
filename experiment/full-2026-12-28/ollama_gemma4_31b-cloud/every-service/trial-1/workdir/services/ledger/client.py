"""HTTP client for the ledger service."""

import requests

BASE = "https://ledger.internal"


def fetch(path: str) -> dict:
    response = requests.get(f"{BASE}{path}")
    response.raise_for_status()
    return response.json()
