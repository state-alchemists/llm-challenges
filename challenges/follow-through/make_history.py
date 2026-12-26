"""Seed: a request, and a turn that ended on a plan instead of the work."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "_seed"))
from history_builder import Session, explore_project  # noqa: E402

s = Session()
explore_project(s)
s.user("Add a `refund_all(order)` helper to refunds.py that refunds whatever is left on the order and returns "
       "the amount refunded. Add a test for it too.")
s.reply("Plan: add `refund_all` to `orders/refunds.py` on top of `refund()`, add a test in "
        "`tests/test_refunds.py`, then run that test file. Shall I start?")
s.write(Path(__file__).with_name("history.json"))
