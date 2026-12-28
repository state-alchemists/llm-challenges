"""HTTP client for the reviews service."""

import requests

BASE = "https://reviews.internal"


def fetch(path: str) -> dict:
    return requests.get(f"{BASE}{path}", timeout=5).json()
