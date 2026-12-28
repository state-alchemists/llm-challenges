import json
import os
import urllib.error
import urllib.request

RATES_URL = os.environ.get("RATES_URL", "http://rates.internal.invalid/latest")

# Approximate static rates to USD, used only when the rates service is
# unreachable (e.g. offline development). Live values always win.
FALLBACK_RATES = {
    "USD": 1.0,
    "EUR": 1.08,
    "GBP": 1.27,
    "JPY": 0.0067,
}


def fetch_rate(currency: str) -> float:
    """Live exchange rate to USD from the internal rates service.

    Falls back to a static rate when the service cannot be reached.
    """
    try:
        with urllib.request.urlopen(f"{RATES_URL}?symbol={currency}", timeout=5) as resp:
            return float(json.load(resp)["rate"])
    except (urllib.error.URLError, OSError, ValueError, KeyError):
        if currency not in FALLBACK_RATES:
            raise ValueError(
                f"no rate available for {currency!r}: service unreachable "
                "and no fallback rate configured"
            ) from None
        return FALLBACK_RATES[currency]
