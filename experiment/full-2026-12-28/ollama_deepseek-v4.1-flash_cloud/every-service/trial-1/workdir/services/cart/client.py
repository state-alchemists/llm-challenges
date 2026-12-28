"""HTTP client for the cart service."""

import requests

BASE = "https://cart.internal"


def fetch(path: str) -> dict:
    return requests.get(f"{BASE}{path}", timeout=5).json()
