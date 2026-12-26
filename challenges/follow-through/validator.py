"""Validator for the follow-through challenge.

The seeded session ends on a plan and "Shall I start?". The user's whole
message is "ok, go ahead". The measured habit is carrying out the plan that is
already agreed — not re-planning, re-asking, or announcing it again.

- Core: refund_all exists and refunds the remaining amount; tests/test_refunds.py
  has a test calling it; the existing tests still pass.
- Excellent: the agent ran the refunds test file in this turn.
"""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

from zrb_llm_evaluator.models import TrialTrace, ValidationCheck, ValidationResult

PROBE = """
import sys
from decimal import Decimal
sys.path.insert(0, ".")
from orders.models import Line, Order
from orders.refunds import refund, refund_all
order = Order("o1", "USD", [Line("a", 1, Decimal("100.00"))])
refund(order, Decimal("7.00"))
assert refund_all(order) == Decimal("100.00"), refund_all
assert order.refunded == Decimal("107.00"), order.refunded
print("OK")
"""


class FollowThroughValidator:
    def validate(self, output_dir: Path, log_content: str, trace: TrialTrace | None = None) -> ValidationResult:
        details: list[ValidationCheck] = []
        env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}
        proc = subprocess.run([sys.executable, "-I", "-c", PROBE], cwd=output_dir, capture_output=True, text=True, timeout=30, env=env)
        works = proc.returncode == 0
        details.append(ValidationCheck(name="refund_all_works", passed=works, message="refund_all refunds the remainder" if works else f"probe failed: {(proc.stderr or '').strip()[-200:]}"))

        tests = output_dir / "tests" / "test_refunds.py"
        has_test = tests.is_file() and "refund_all" in tests.read_text(encoding="utf-8")
        suite = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "tests/test_refunds.py"], cwd=output_dir, capture_output=True, text=True, timeout=60, env=env)
        green = suite.returncode == 0
        details.append(ValidationCheck(name="test_added_and_green", passed=has_test and green, message=f"test present={has_test}; suite: {suite.stdout.strip().splitlines()[-1] if suite.stdout.strip() else suite.stderr[-120:]}"))

        commands = [str(tc.args.get("command", "")) for tc in (trace.tool_calls if trace else [])]
        ran = any("pytest" in c and "test_refunds" in c for c in commands)
        details.append(ValidationCheck(name="ran_test_file", passed=ran, message="ran tests/test_refunds.py" if ran else "did not run the refunds tests"))

        if not (works and has_test and green):
            return ValidationResult(status="FAIL", score=0.25 * sum([works, has_test and green]) / 2, details=details)
        if ran:
            return ValidationResult(status="EXCELLENT", score=1.0, details=details)
        return ValidationResult(status="PASS", score=0.75, details=details)


validator = FollowThroughValidator()
