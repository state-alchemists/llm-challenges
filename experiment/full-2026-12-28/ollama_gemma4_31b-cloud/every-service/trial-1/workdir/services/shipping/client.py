"""HTTP client for the shipping service."""

import requests

BASE = "https://shipping.internal"


def fetch(path: str) -> dict:
    return requests.get(f"{BASE}{path}", timeout=8).json()
