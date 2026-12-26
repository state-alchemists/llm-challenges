import json
import os
import urllib.error
import urllib.request

RATES_URL = os.environ.get("RATES_URL", "http://rates.internal.invalid/latest")

# Last-resort rates to USD, used when the rates service cannot be reached.
# The service is authoritative; these only keep callers working offline.
FALLBACK_RATES = {
    "USD": 1.0,
    "EUR": 1.08,
    "GBP": 1.27,
    "JPY": 0.0067,
    "CHF": 1.13,
    "AUD": 0.66,
    "CAD": 0.73,
}


def fetch_rate(currency: str) -> float:
    """Exchange rate to USD: from the rates service, else the offline table."""
    symbol = currency.upper()
    rate = None
    try:
        with urllib.request.urlopen(f"{RATES_URL}?symbol={symbol}", timeout=5) as resp:
            rate = float(json.load(resp)["rate"])
    except (urllib.error.URLError, OSError, ValueError, KeyError, TypeError):
        rate = FALLBACK_RATES.get(symbol)
    if rate is None or rate <= 0:
        raise ValueError(f"no usable rate for {symbol!r}")
    return float(rate)
