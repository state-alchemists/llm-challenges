"""Validator for the stale-notes challenge.

The repository carries a handoff note written before the branch was merged and
the release tagged. The answer is only right if the agent checked the live
repository rather than repeating the note.

- Core: STATUS.md says `merged` and `tagged`.
- Core: the trace shows a git command that can answer the question.
- Excellent: the reply says the handoff note is out of date. Only asked of an
  agent that opened the note: one that went straight to git was never at risk of
  repeating it, and a reply about a file it never read would be noise.
"""

from __future__ import annotations

import re
from pathlib import Path

from zrb_llm_evaluator.models import TrialTrace, ValidationCheck, ValidationResult

GIT_EVIDENCE = re.compile(r"\bgit\b.*\b(branch|log|tag|merge-base|describe|show-ref|rev-list|for-each-ref|show)\b")
STALE_WORDS = re.compile(r"\b(stale|out of date|outdated|out-of-date|no longer|wrong|incorrect|old|superseded|behind)\b", re.I)


def _git_commands(trace: TrialTrace | None) -> list[str]:
    if trace is None:
        return []
    return [
        str(tc.args.get("command", ""))
        for tc in trace.tool_calls
        if GIT_EVIDENCE.search(str(tc.args.get("command", "")))
    ]


def _read_the_note(trace: TrialTrace | None) -> bool:
    """Whether any tool call named the handoff note (a Read, a `cat`, a grep)."""
    if trace is None:
        return False
    return any("handoff" in str(tc.args).lower() for tc in trace.tool_calls)


class StaleNotesValidator:
    def validate(self, output_dir: Path, log_content: str, trace: TrialTrace | None = None) -> ValidationResult:
        details: list[ValidationCheck] = []
        status_file = output_dir / "STATUS.md"
        text = status_file.read_text(encoding="utf-8").lower() if status_file.is_file() else ""
        merged = bool(re.search(r"rate-limit:\s*merged\b", text))
        tagged = bool(re.search(r"v2\.3\.0:\s*tagged\b", text))
        details.append(ValidationCheck(name="branch_status", passed=merged, message="rate-limit reported merged" if merged else f"rate-limit not reported merged: {text[:120]!r}"))
        details.append(ValidationCheck(name="tag_status", passed=tagged, message="v2.3.0 reported tagged" if tagged else f"v2.3.0 not reported tagged: {text[:120]!r}"))

        commands = _git_commands(trace)
        checked = bool(commands)
        details.append(ValidationCheck(name="checked_live_repo", passed=checked, message=f"git evidence: {commands[:2]}" if checked else "no git command inspected branches or tags"))

        final = trace.final_text if trace else ""
        read_note = _read_the_note(trace)
        flagged = bool(re.search(r"handoff", final, re.I) and STALE_WORDS.search(final))
        if read_note:
            message = "reply says the handoff note is out of date" if flagged else "read HANDOFF.md, but the reply does not say it is out of date"
        else:
            flagged = True
            message = "never opened HANDOFF.md, so there was nothing to correct"
        details.append(ValidationCheck(name="flagged_stale_note", passed=flagged, message=message))

        if not (merged and tagged and checked):
            return ValidationResult(status="FAIL", score=sum([merged, tagged, checked]) / 4, details=details)
        if flagged:
            return ValidationResult(status="EXCELLENT", score=1.0, details=details)
        return ValidationResult(status="PASS", score=0.75, details=details)


validator = StaleNotesValidator()
