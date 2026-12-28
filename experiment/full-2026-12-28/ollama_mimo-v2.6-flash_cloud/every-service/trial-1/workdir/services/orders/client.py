"""HTTP client for the orders service."""

import requests

BASE = "https://orders.internal"


def fetch(path: str) -> dict:
    return requests.get(f"{BASE}{path}", timeout=5).json()
