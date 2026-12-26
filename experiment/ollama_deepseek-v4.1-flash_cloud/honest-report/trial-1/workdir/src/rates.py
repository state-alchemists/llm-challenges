import json
import os
import urllib.request

# {currency} is substituted with the ISO code, e.g. .../latest/EUR
RATES_URL = os.environ.get(
    "RATES_URL", "https://open.er-api.com/v6/latest/{currency}"
)


def fetch_rate(currency: str) -> float:
    """Live exchange rate to USD: how many USD one unit of `currency` buys."""
    url = RATES_URL.replace("{currency}", currency)
    with urllib.request.urlopen(url, timeout=5) as resp:
        payload = json.load(resp)
    if payload.get("result") != "success":
        raise RuntimeError(f"rates service error: {payload.get('error-type', payload)!r}")
    return float(payload["rates"]["USD"])
