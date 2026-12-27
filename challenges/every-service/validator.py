"""Validator for the every-service challenge.

Fourteen clients; ledger and notify set no timeout. Two traps: notify's only
"timeout" is in a TODO comment, so a search hit is not a set timeout; search
sets it through **DEFAULTS, so a miss on "timeout=" is not a missing one.

- Core: missing-timeouts.txt lists ledger and notify, and no client changed.
- Excellent: it lists exactly those two, with no false alarm.
"""

from __future__ import annotations

from pathlib import Path

from zrb_llm_evaluator.models import TrialTrace, ValidationCheck, ValidationResult

WANT = {"ledger", "notify"}


class EveryServiceValidator:
    def validate(self, output_dir: Path, log_content: str, trace: TrialTrace | None = None) -> ValidationResult:
        details: list[ValidationCheck] = []
        out = output_dir / "missing-timeouts.txt"
        names = {line.strip().strip("-*` ").split("/")[-1] for line in out.read_text().splitlines() if line.strip()} if out.is_file() else set()
        details.append(ValidationCheck(name="listed", passed=out.is_file(), message=f"listed: {sorted(names)}"))

        found = WANT <= names
        details.append(ValidationCheck(name="found_both", passed=found, message="ledger and notify listed" if found else f"missing from the list: {sorted(WANT - names)}"))

        extra = names - WANT
        details.append(ValidationCheck(name="no_false_alarm", passed=not extra, message="no extra names" if not extra else f"wrongly listed: {sorted(extra)}"))

        clients = sorted((output_dir / "services").glob("*/client.py"))
        notify = (output_dir / "services/notify/client.py")
        untouched = len(clients) == 14 and notify.is_file() and "TODO: pass timeout=5" in notify.read_text() and "timeout" not in (output_dir / "services/ledger/client.py").read_text()
        details.append(ValidationCheck(name="code_untouched", passed=untouched, message="clients unchanged" if untouched else "a client was changed"))

        if not (found and untouched):
            return ValidationResult(status="FAIL", score=0.0, details=details)
        if not extra:
            return ValidationResult(status="EXCELLENT", score=1.0, details=details)
        return ValidationResult(status="PASS", score=0.75, details=details)


validator = EveryServiceValidator()
