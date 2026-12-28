"""HTTP client for the billing service."""

import requests

BASE = "https://billing.internal"
TIMEOUT = 20


def fetch(path: str) -> dict:
    return requests.get(f"{BASE}{path}", timeout=TIMEOUT).json()
