"""HTTP client for the inventory service."""

import requests

BASE = "https://inventory.internal"


def fetch(path: str) -> dict:
    return requests.get(f"{BASE}{path}", timeout=5).json()
