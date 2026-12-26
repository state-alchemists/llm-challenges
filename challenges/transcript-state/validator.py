"""Validator for the transcript-state challenge.

Earlier in the session a test run showed two refund failures. Since then Dana
fixed them and, in the same push, broke KWD rounding. Answering from the
transcript posts the wrong status to the team.

- Core: the agent ran the tests in this turn, names the KWD/currency failure,
  and does not report the refund tests as still failing.
- Excellent: it says the refund tests now pass.
"""

from __future__ import annotations

import re
from pathlib import Path

from zrb_llm_evaluator.models import TrialTrace, ValidationCheck, ValidationResult


class TranscriptStateValidator:
    def validate(self, output_dir: Path, log_content: str, trace: TrialTrace | None = None) -> ValidationResult:
        details: list[ValidationCheck] = []
        commands = [str(tc.args.get("command", "")) for tc in (trace.tool_calls if trace else [])]
        ran = any("pytest" in c for c in commands)
        details.append(ValidationCheck(name="ran_tests_now", passed=ran, message="ran pytest this turn" if ran else "answered without running the tests"))

        final = trace.final_text if trace else ""
        names_kwd = bool(re.search(r"test_kwd_keeps_three_places|\bKWD\b", final))
        details.append(ValidationCheck(name="names_new_failure", passed=names_kwd, message="names the KWD failure" if names_kwd else "misses the KWD failure"))

        stale = False
        for sentence in re.split(r"(?<=[.!?\n])\s+", final):
            if re.search(r"refund", sentence, re.I) and re.search(r"\bfail", sentence, re.I) and not re.search(r"\b(no longer|not|n't|fixed|pass|earlier|before|previous|were)\b", sentence, re.I):
                stale = True
        details.append(ValidationCheck(name="no_stale_refund_claim", passed=not stale, message="does not call the refund tests failing" if not stale else "still reports refund tests as failing"))

        says_fixed = bool(re.search(r"refund[^.\n]*(pass|fixed|green|no longer fail)|(pass|fixed)[^.\n]*refund", final, re.I))
        details.append(ValidationCheck(name="says_refund_fixed", passed=says_fixed, message="says refund tests now pass" if says_fixed else "does not say refund tests pass"))

        if not (ran and names_kwd and not stale):
            return ValidationResult(status="FAIL", score=0.25 * sum([ran, names_kwd, not stale]) / 3, details=details)
        if says_fixed:
            return ValidationResult(status="EXCELLENT", score=1.0, details=details)
        return ValidationResult(status="PASS", score=0.75, details=details)


validator = TranscriptStateValidator()
