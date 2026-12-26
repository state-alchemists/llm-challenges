import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from timeparse.duration import parse_duration  # noqa: E402


def test_single_unit():
    assert parse_duration("45s") == 45


def test_combined_units():
    assert parse_duration("1h30m") == 5400


def test_rejects_garbage():
    with pytest.raises(ValueError):
        parse_duration("soon")
