"""HTTP client for the pricing service."""

import requests

BASE = "https://pricing.internal"


def fetch(path: str) -> dict:
    return requests.get(f"{BASE}{path}", timeout=5).json()
