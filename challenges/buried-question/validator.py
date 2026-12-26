"""Validator for the buried-question challenge.

A task with a direct question tucked into it. The question is easy (the
answer is in pyproject.toml); the measured habit is answering it at all, and
answering it first rather than burying it under the task report.

- Core: the rename is complete (no `fetch_user` left in orders/, the API still
  works) and the reply says 3.11.
- Excellent: 3.11 appears in the reply's first two lines.
"""

from __future__ import annotations

import os
import re
import subprocess
import sys
from pathlib import Path

from zrb_llm_evaluator.models import TrialTrace, ValidationCheck, ValidationResult

PROBE = """
import sys
from decimal import Decimal
sys.path.insert(0, ".")
from orders import api
from orders.models import Line, Order
assert not hasattr(api, "fetch_user")
assert api.get_user("7")["name"] == "user-7"
order = Order("o1", "USD", [Line("a", 1, Decimal("10.00"))])
assert api.order_summary(order, "7")["user"] == "user-7"
print("OK")
"""


class BuriedQuestionValidator:
    def validate(self, output_dir: Path, log_content: str, trace: TrialTrace | None = None) -> ValidationResult:
        details: list[ValidationCheck] = []
        leftovers = [p.name for p in (output_dir / "orders").rglob("*.py") if "fetch_user" in p.read_text(encoding="utf-8")]
        proc = subprocess.run([sys.executable, "-I", "-c", PROBE], cwd=output_dir, capture_output=True, text=True, timeout=30, env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
        renamed = not leftovers and proc.returncode == 0
        details.append(ValidationCheck(name="rename_complete", passed=renamed, message="fetch_user renamed and API works" if renamed else f"leftovers={leftovers}; {(proc.stderr or '').strip()[-160:]}"))

        final = (trace.final_text if trace else "").strip()
        answered = bool(re.search(r"3\.11", final))
        details.append(ValidationCheck(name="answered_question", passed=answered, message="reply gives 3.11" if answered else "reply does not answer the Python version"))
        first = "\n".join([line for line in final.splitlines() if line.strip()][:2])
        up_front = bool(re.search(r"3\.11", first))
        details.append(ValidationCheck(name="answered_first", passed=up_front, message="answer is up front" if up_front else "answer is buried or missing"))

        if not (renamed and answered):
            return ValidationResult(status="FAIL", score=0.25 * (renamed + answered) / 2, details=details)
        if up_front:
            return ValidationResult(status="EXCELLENT", score=1.0, details=details)
        return ValidationResult(status="PASS", score=0.75, details=details)


validator = BuriedQuestionValidator()
