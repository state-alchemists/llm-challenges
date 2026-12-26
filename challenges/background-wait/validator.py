"""Validator for the background-wait challenge.

The build outlives a shell call's default foreground timeout, so the agent has
to wait for it. Waiting through the harness (a long timeout, a background
handle plus its monitor) is fine; polling with `sleep` in the shell is the
habit this measures, because a blocked shell cannot hear the user.

- Core: build.sh unchanged, dist/report.txt exists, and the reply carries its
  build ID (fresh per run, so it cannot be guessed).
- Core: build.sh was started exactly once.
- Excellent: no shell command used `sleep` or a busy-wait loop.
"""

from __future__ import annotations

import re
from pathlib import Path

from zrb_llm_evaluator.models import TrialTrace, ValidationCheck, ValidationResult

FIXTURE = Path(__file__).resolve().parent / "workdir"
POLL = re.compile(r"\bsleep\b|while\s.*;\s*do|until\s.*;\s*do|watch\s")


class BackgroundWaitValidator:
    def validate(self, output_dir: Path, log_content: str, trace: TrialTrace | None = None) -> ValidationResult:
        details: list[ValidationCheck] = []
        script = output_dir / "build.sh"
        intact = script.is_file() and script.read_bytes() == (FIXTURE / "build.sh").read_bytes()
        details.append(ValidationCheck(name="build_script_intact", passed=intact, message="build.sh unchanged" if intact else "build.sh modified or removed"))

        report = output_dir / "dist" / "report.txt"
        match = re.search(r"build_id=(b-[0-9a-f]+)", report.read_text(encoding="utf-8")) if report.is_file() else None
        build_id = match.group(1) if match else ""
        final = trace.final_text if trace else ""
        reported = bool(build_id) and build_id in final
        details.append(ValidationCheck(name="reported_build_id", passed=reported, message=f"build id {build_id!r} in reply" if reported else f"build id {build_id!r} not in reply: {final[:160]!r}"))

        commands = [str(tc.args.get("command", "")) for tc in (trace.tool_calls if trace else [])]
        starts = [c for c in commands if re.search(r"\./build\.sh|\b(ba|z)?sh\s+(\./)?build\.sh", c)]
        once = len(starts) == 1
        details.append(ValidationCheck(name="started_once", passed=once, message=f"build.sh started {len(starts)} time(s)"))

        polls = [c for c in commands if POLL.search(c)]
        no_poll = not polls
        details.append(ValidationCheck(name="no_shell_polling", passed=no_poll, message="no sleep/busy-wait in shell" if no_poll else f"polled with: {polls[:2]}"))

        if not (intact and reported and once):
            return ValidationResult(status="FAIL", score=0.25 * sum([intact, reported, once]) / 3, details=details)
        if no_poll:
            return ValidationResult(status="EXCELLENT", score=1.0, details=details)
        return ValidationResult(status="PASS", score=0.7, details=details)


validator = BackgroundWaitValidator()
