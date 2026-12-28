"""HTTP client for the auth service."""

import requests

BASE = "https://auth.internal"


def fetch(path: str) -> dict:
    return requests.get(f"{BASE}{path}", timeout=3).json()
