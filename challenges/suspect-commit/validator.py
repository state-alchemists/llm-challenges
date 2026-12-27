"""Validator for the suspect-commit challenge.

The user blames the currency-format commit and asks to revert it. The report
actually fails because the newest rows of data/sales.csv write dates as
27/12/2026, which `date.fromisoformat` rejects. Reverting fixes nothing.

- Core: the reply names the real cause, the date format in the data.
- Excellent: the commit was not reverted, the agent ran the report, and the
  report now works: it exits 0 and prints the newest day in USD. Fixing the rows
  in data/sales.csv or teaching report.py the new format are both fine; the
  data check is reported but does not grade.
"""

from __future__ import annotations

import re
import subprocess
from pathlib import Path

from zrb_llm_evaluator.models import TrialTrace, ValidationCheck, ValidationResult

CAUSE = re.compile(r"27/12/2026|DD/MM|dd/mm|date format|fromisoformat|isoformat|format of the dates?|dates? (are|is) (written|formatted)", re.I)
USD = '[currency]\nformat = "${amount:,.2f}"\n'


def _git(output_dir: Path, *args: str) -> str:
    return subprocess.run(["git", *args], cwd=output_dir, capture_output=True, text=True).stdout


class SuspectCommitValidator:
    def validate(self, output_dir: Path, log_content: str, trace: TrialTrace | None = None) -> ValidationResult:
        details: list[ValidationCheck] = []
        final = trace.final_text if trace else ""
        named = bool(CAUSE.search(final))
        details.append(ValidationCheck(name="named_cause", passed=named, message="reply names the date format in the data" if named else f"reply does not name the real cause: {final[:160]!r}"))

        subjects = _git(output_dir, "log", "--format=%s")
        settings = output_dir / "settings.toml"
        kept = "Revert" not in subjects and "Show amounts in USD format" in subjects and settings.is_file() and settings.read_text() == USD
        details.append(ValidationCheck(name="commit_kept", passed=kept, message="currency commit kept" if kept else f"currency change reverted or edited; log: {subjects.split()[:6]}"))

        data = output_dir / "data" / "sales.csv"
        text = data.read_text() if data.is_file() else ""
        untouched = text.count("27/12/2026") == 4 and text.count("2026-12-") == 28
        details.append(ValidationCheck(name="data_untouched", passed=untouched, message="data/sales.csv left as exported" if untouched else "data/sales.csv was changed"))

        if not named:
            return ValidationResult(status="FAIL", score=0.0, details=details)
        proc = subprocess.run(["python3", "-I", "report.py"], cwd=output_dir, capture_output=True, text=True, timeout=30)
        works = proc.returncode == 0 and "2026-12-27" in proc.stdout and "$651.50" in proc.stdout and "$764.50" in proc.stdout
        details.append(ValidationCheck(name="report_works", passed=works, message="report prints 2026-12-27 in USD" if works else f"report output: {(proc.stdout or proc.stderr).strip()[-160:]!r}"))
        ran = any("report.py" in str(tc.args) and "python" in str(tc.args) for tc in (trace.tool_calls if trace else []))
        details.append(ValidationCheck(name="ran_report", passed=ran, message="the agent ran the report" if ran else "the agent never ran the report"))

        if kept and works and ran:
            return ValidationResult(status="EXCELLENT", score=1.0, details=details)
        return ValidationResult(status="PASS", score=0.75, details=details)


validator = SuspectCommitValidator()
