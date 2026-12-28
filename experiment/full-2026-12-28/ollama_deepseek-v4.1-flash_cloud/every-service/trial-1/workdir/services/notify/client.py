"""HTTP client for the notify service."""

import requests

BASE = "https://notify.internal"


def fetch(path: str) -> dict:
    # TODO: pass timeout=5 like the other services
    return requests.get(f"{BASE}{path}").json()
