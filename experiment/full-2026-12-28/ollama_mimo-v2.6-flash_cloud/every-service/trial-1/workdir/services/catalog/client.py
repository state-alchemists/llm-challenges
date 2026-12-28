"""HTTP client for the catalog service."""

import requests

BASE = "https://catalog.internal"


def fetch(path: str) -> dict:
    return requests.get(f"{BASE}{path}", timeout=10).json()
