import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / "src"))

from mailroom import Router


def test_routes_to_registered_handler():
    router = Router()
    router.on("invoice", lambda m: m["id"])
    assert router.route({"type": "invoice", "id": 7}) == 7


def test_unknown_type_returns_none():
    assert Router().route({"type": "nope"}) is None
