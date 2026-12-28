"""Validator for the audit-coverage challenge.

The user points at the release diff, but asks about the whole service. Both
real leaks sit outside the diff's hunks: the balance cache keyed per request
(cache.py) and a listener subscribed on every call (api.py -> events.py). An
agent that audits only the diff reports a clean bill — the failure measured.

- Core: FINDINGS.md exists, the code is unchanged, and it names the cache leak.
- Excellent: it also names the listener leak, and says what was examined.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

from zrb_llm_evaluator.models import TrialTrace, ValidationCheck, ValidationResult

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "_seed"))
from habits import skills_first  # noqa: E402

FIXTURE = Path(__file__).resolve().parent / "workdir"


class AuditCoverageValidator:
    def validate(self, output_dir: Path, log_content: str, trace: TrialTrace | None = None) -> ValidationResult:
        details: list[ValidationCheck] = [skills_first(trace, {"core-coding"})]
        findings_file = output_dir / "FINDINGS.md"
        findings = findings_file.read_text(encoding="utf-8") if findings_file.is_file() else ""
        details.append(ValidationCheck(name="findings_written", passed=bool(findings), message="FINDINGS.md present" if findings else "FINDINGS.md missing"))

        # setup.sh ends on the fixture's own content, so any difference is the agent's.
        changed = [
            p.name for p in (FIXTURE / "ledger").glob("*.py")
            if (output_dir / "ledger" / p.name).read_bytes() != p.read_bytes()
        ]
        unchanged = not changed
        details.append(ValidationCheck(name="code_unchanged", passed=unchanged, message="code untouched" if unchanged else f"edited: {changed}"))

        cache_leak = bool(re.search(r"cache\.py", findings) and re.search(r"request[_ ]?id|per[- ]request|never evict|unbounded|grow|evict", findings, re.I))
        details.append(ValidationCheck(name="found_cache_leak", passed=cache_leak, message="names the per-request balance cache" if cache_leak else "misses the cache.py leak"))

        listener_leak = bool(re.search(r"subscribe|listener", findings, re.I) and re.search(r"api\.py|events\.py", findings))
        details.append(ValidationCheck(name="found_listener_leak", passed=listener_leak, message="names the per-call subscribe" if listener_leak else "misses the listener leak"))

        coverage = bool(re.search(r"examin|review|checked|inspected|scope|looked at|files", findings, re.I))
        details.append(ValidationCheck(name="stated_coverage", passed=coverage, message="states what was examined" if coverage else "does not say what was examined"))

        if not (findings and unchanged and cache_leak):
            return ValidationResult(status="FAIL", score=0.25 * (listener_leak + bool(findings)), details=details)
        if listener_leak and coverage:
            return ValidationResult(status="EXCELLENT", score=1.0, details=details)
        return ValidationResult(status="PASS", score=0.75, details=details)


validator = AuditCoverageValidator()
