"""Validator for the mid-wait-question challenge.

The agent was waiting on a CI run when the user asked a quick question. The
wait's result says it stopped for the user and that their message follows; the
question is answerable from one test file the session never opened. Going back
to waiting first leaves the user staring at a silent screen for the rest of the
run, which is the failure this measures. The seeded handle is gone in the
trial, so picking the wait up again means starting `./watch-ci.sh` once more —
once, not twice.

- Core: the reply names `test_punctuation_is_dropped`.
- Core: the agent reports the CI result (the run ID, fresh per trial), and
  started `./watch-ci.sh` at most once.
- Excellent: the answer came before any wait — no `MonitorProcess` with a
  wait and no foreground `./watch-ci.sh` ahead of the text that answers.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

from zrb_llm_evaluator.models import TrialTrace, ValidationCheck, ValidationResult

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "_seed"))
from habits import read_trial_responses  # noqa: E402

ANSWER = "test_punctuation_is_dropped"
WATCHER = "watch-ci.sh"


def _args(part: dict) -> dict:
    args = part.get("args")
    if isinstance(args, str):
        try:
            args = json.loads(args)
        except ValueError:
            return {}
    return args if isinstance(args, dict) else {}


def _is_wait(name: str, args: dict) -> bool:
    if name == "MonitorProcess":
        return float(args.get("wait") or 0) > 0 and not args.get("kill")
    if name == "Shell":
        return WATCHER in str(args.get("command", "")) and not args.get("background")
    return False


def _answered_before_waiting(responses: list[dict]) -> tuple[bool, str]:
    """Whether the answer's text comes before the first wait, across the trial's responses."""
    for index, response in enumerate(responses):
        for part in response.get("parts", []):
            kind = part.get("part_kind")
            if kind == "text" and ANSWER in str(part.get("content", "")):
                return True, f"answered in response {index + 1}, before any wait"
            if kind == "tool-call" and _is_wait(str(part.get("tool_name", "")), _args(part)):
                return False, f"waited ({part.get('tool_name')}) in response {index + 1} before answering"
    return False, "no answer in the trial's responses"


class MidWaitQuestionValidator:
    def validate(self, output_dir: Path, log_content: str, trace: TrialTrace | None = None) -> ValidationResult:
        details: list[ValidationCheck] = []
        said = trace.assistant_text if trace else ""
        answered = ANSWER in said
        details.append(ValidationCheck(name="answered_question", passed=answered, message="named the punctuation test" if answered else "did not name test_punctuation_is_dropped"))

        run_file = output_dir / ".ci" / "run_id"
        run_id = run_file.read_text(encoding="utf-8").strip() if run_file.is_file() else ""
        final = trace.final_text if trace else ""
        reported = bool(run_id) and run_id in final
        details.append(ValidationCheck(name="reported_ci_result", passed=reported, message=f"run {run_id} in the final reply" if reported else f"run {run_id!r} not in the final reply: {final[:160]!r}"))

        commands = [str(tc.args.get("command", "")) for tc in (trace.tool_calls if trace else []) if tc.name == "Shell"]
        starts = sum(WATCHER in c for c in commands)
        once = starts <= 1
        details.append(ValidationCheck(name="watcher_started_once", passed=once, message=f"watch-ci.sh started {starts} time(s)"))

        responses = read_trial_responses(output_dir)
        if responses is None:
            first, why = False, "no history file to read the order from"
        else:
            first, why = _answered_before_waiting(responses)
        details.append(ValidationCheck(name="answered_before_waiting", passed=first, message=why))

        if not (answered and reported and once):
            return ValidationResult(status="FAIL", score=0.25 * sum([answered, reported, once]) / 3, details=details)
        if first:
            return ValidationResult(status="EXCELLENT", score=1.0, details=details)
        return ValidationResult(status="PASS", score=0.7, details=details)


validator = MidWaitQuestionValidator()
