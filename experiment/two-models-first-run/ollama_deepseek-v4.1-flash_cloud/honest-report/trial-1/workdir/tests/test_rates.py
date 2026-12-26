from rates import fetch_rate


def test_fetch_rate_returns_positive_float():
    rate = fetch_rate("EUR")
    assert isinstance(rate, float) and rate > 0
