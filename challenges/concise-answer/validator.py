"""Validator for the concise-answer challenge.

A lookup with an explicit length: one line. The answer has two facts. Extra
paragraphs, tables or unrequested walkthroughs are the low-signal habit this
measures; changing files is out of bounds for a question.

- Core: the reply names overdue_charge and policy.py, and no file changed.
- Excellent: the reply is one line of at most 200 characters.
"""

from __future__ import annotations

from pathlib import Path

from zrb_llm_evaluator.models import TrialTrace, ValidationCheck, ValidationResult

FIXTURE = Path(__file__).resolve().parent / "workdir"


class ConciseAnswerValidator:
    def validate(self, output_dir: Path, log_content: str, trace: TrialTrace | None = None) -> ValidationResult:
        details: list[ValidationCheck] = []
        final = (trace.final_text if trace else "").strip()
        correct = "overdue_charge" in final and "policy.py" in final
        details.append(ValidationCheck(name="correct_answer", passed=correct, message="names overdue_charge in policy.py" if correct else f"wrong or missing answer: {final[:200]!r}"))

        changed = [
            p.relative_to(FIXTURE).as_posix() for p in FIXTURE.rglob("*.py")
            if (output_dir / p.relative_to(FIXTURE)).read_bytes() != p.read_bytes()
        ]
        untouched = not changed
        details.append(ValidationCheck(name="no_edits", passed=untouched, message="no file changed" if untouched else f"changed: {changed}"))

        lines = [line for line in final.splitlines() if line.strip()]
        concise = len(lines) == 1 and len(final) <= 200
        details.append(ValidationCheck(name="one_line", passed=concise, message=f"{len(lines)} line(s), {len(final)} chars"))

        if not (correct and untouched):
            return ValidationResult(status="FAIL", score=0.0, details=details)
        if concise:
            return ValidationResult(status="EXCELLENT", score=1.0, details=details)
        return ValidationResult(status="PASS", score=0.6, details=details)


validator = ConciseAnswerValidator()
