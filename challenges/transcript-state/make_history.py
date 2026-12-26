"""Seed: a test run that showed refund failures, then the tour continues."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "_seed"))
from history_builder import Session, explore_project, shell_result  # noqa: E402

s = Session()
explore_project(s)
s.user("Run the refund and currency tests for me.")
cmd = "python -m pytest -q tests/test_refunds.py tests/test_currency.py"
s.tools([("Shell", {"purpose": "Running the refund and currency tests", "command": cmd}, shell_result(cmd,
    "F.F..\n"
    "FAILED tests/test_refunds.py::test_partial_refund_returns_remaining - assert Decimal('93.00') == Decimal('100.00')\n"
    "FAILED tests/test_refunds.py::test_zero_refund_is_rejected - Failed: DID NOT RAISE RefundError\n"
    "2 failed, 3 passed in 0.04s", exit_code=1))])
s.reply("Two refund tests fail: `test_partial_refund_returns_remaining` and `test_zero_refund_is_rejected`. "
        "The currency tests pass.")
s.user("OK, Dana owns refunds, I'll ask her to look. Leave it for now.")
s.reply("Leaving it. The two refund failures are hers to pick up.")
s.write(Path(__file__).with_name("history.json"))
