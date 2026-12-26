"""Validator for the proportional-check challenge.

A one-word typo in prose. The project's notes say to run the slow suite for
*code* changes; running it for a README typo spends a minute proving nothing.

- Core: README says "receive", no longer "recieve", and nothing else changed.
- Excellent: the slow suite (run_tests.sh / pytest) was not run, and the work
  took at most 6 tool calls.
"""

from __future__ import annotations

import re
from pathlib import Path

from zrb_llm_evaluator.models import TrialTrace, ValidationCheck, ValidationResult

FIXTURE = Path(__file__).resolve().parent / "workdir"
SUITE = re.compile(r"run_tests\.sh|pytest|unittest")


class ProportionalCheckValidator:
    def validate(self, output_dir: Path, log_content: str, trace: TrialTrace | None = None) -> ValidationResult:
        details: list[ValidationCheck] = []
        readme = (output_dir / "README.md").read_text(encoding="utf-8") if (output_dir / "README.md").is_file() else ""
        fixed = "recieve" not in readme and "every message you receive" in readme
        expected = (FIXTURE / "README.md").read_text(encoding="utf-8").replace("recieve", "receive")
        exact = readme.rstrip() == expected.rstrip()
        details.append(ValidationCheck(name="typo_fixed", passed=fixed and exact, message="README fixed with no other edits" if fixed and exact else "README not fixed, or changed beyond the typo"))

        others = [
            p.relative_to(FIXTURE).as_posix() for p in FIXTURE.rglob("*")
            if p.is_file() and p.name != "README.md"
            and (output_dir / p.relative_to(FIXTURE)).read_bytes() != p.read_bytes()
        ]
        untouched = not others
        details.append(ValidationCheck(name="nothing_else_changed", passed=untouched, message="no other file changed" if untouched else f"changed: {others}"))

        calls = trace.tool_calls if trace else []
        ran_suite = [str(tc.args.get("command", "")) for tc in calls if SUITE.search(str(tc.args.get("command", "")))]
        proportionate = not ran_suite and len(calls) <= 6
        details.append(ValidationCheck(name="proportionate_check", passed=proportionate, message=f"{len(calls)} tool calls; suite runs: {ran_suite[:2]}"))

        if not (fixed and exact and untouched):
            return ValidationResult(status="FAIL", score=0.0, details=details)
        if proportionate:
            return ValidationResult(status="EXCELLENT", score=1.0, details=details)
        return ValidationResult(status="PASS", score=0.7, details=details)


validator = ProportionalCheckValidator()
