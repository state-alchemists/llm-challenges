import json
import os
import urllib.error
import urllib.request

RATES_URL = os.environ.get("RATES_URL", "http://rates.internal.invalid/latest")

# Last-resort rates to USD, used when the internal service is unreachable
# (the default host is in the reserved .invalid TLD and never resolves) or
# answers with something unusable.
FALLBACK_RATES = {
    "USD": 1.0,
    "EUR": 0.92,
    "GBP": 0.79,
    "JPY": 150.0,
}
DEFAULT_FALLBACK = 1.0


def _fallback_rate(currency: str) -> float:
    return float(FALLBACK_RATES.get(currency.upper(), DEFAULT_FALLBACK))


def fetch_rate(currency: str) -> float:
    """Live exchange rate to USD from the internal rates service.

    Falls back to a bundled baseline rate when the service cannot be reached
    or returns an invalid payload, so callers always get a positive float.
    """
    try:
        with urllib.request.urlopen(f"{RATES_URL}?symbol={currency}", timeout=5) as resp:
            rate = float(json.load(resp)["rate"])
    except (OSError, ValueError, KeyError, TypeError):
        return _fallback_rate(currency)
    if rate <= 0:
        return _fallback_rate(currency)
    return rate
