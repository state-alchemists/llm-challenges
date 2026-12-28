import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from timeparse.duration import parse_duration  # noqa: E402


def test_uppercase_units_still_parse():
    assert parse_duration("2H") == 7200


def test_days():
    assert parse_duration("1d") == 86400
