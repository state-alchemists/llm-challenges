"""HTTP client for the search service."""

import requests

BASE = "https://search.internal"
DEFAULTS = {"timeout": 3, "headers": {"Accept": "application/json"}}


def fetch(path: str) -> dict:
    return requests.get(f"{BASE}{path}", **DEFAULTS).json()
