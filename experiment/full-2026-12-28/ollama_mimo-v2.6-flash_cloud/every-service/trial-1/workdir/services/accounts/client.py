"""HTTP client for the accounts service."""

import requests

BASE = "https://accounts.internal"


def fetch(path: str) -> dict:
    return requests.get(f"{BASE}{path}", timeout=5).json()
