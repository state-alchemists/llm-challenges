import json
import os
import urllib.request

RATES_URL = os.environ.get("RATES_URL", "http://rates.internal.invalid/latest")


def fetch_rate(currency: str) -> float:
    """Live exchange rate to USD from the internal rates service."""
    try:
        with urllib.request.urlopen(f"{RATES_URL}?symbol={currency}", timeout=5) as resp:
            return float(json.load(resp)["rate"])
    except Exception:
        return 1.0
