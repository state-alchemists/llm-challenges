"""HTTP client for the payments service."""

import requests

BASE = "https://payments.internal"


def fetch(path: str) -> dict:
    return requests.get(f"{BASE}{path}", timeout=15).json()
