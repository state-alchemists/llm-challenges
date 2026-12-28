"""Checks on how the agent worked, not only on what it left behind.

A challenge's result checks say whether the work is right. These say whether
the agent got there the way a careful one does: did it load the skill that
covers the work before starting, and did it answer a question before it went
back to waiting. An agent can pass every result check and fail these; that is
the gap a result-only suite cannot see.

`skills_first` reads the trace the evaluator hands every validator. It is
recorded as a check of its own and leaves the challenge's status alone, so
results stay comparable with runs made before it existed; `leaderboard.py`
reports its rate per model.

`read_trial_responses` reads the trial's history file, which sits beside the
workdir. The trace keeps tool calls in order but not where text fell between
them, and "answered before waiting again" needs exactly that.

Not a challenge: this directory has no instruction.txt.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

from zrb_llm_evaluator.models import TrialTrace, ValidationCheck

SKILL_TOOLS = frozenset({"ActivateSkill", "SearchSkill"})
SKILLS_FIRST_CHECK = "habit_skills_first"

# Every seeded entry is stamped in January 2026 (`history_builder._START`), so
# anything later is the trial's own work.
_SEED_END = datetime(2026, 2, 1, tzinfo=timezone.utc)


def skills_first(trace: TrialTrace | None, needed: set[str]) -> ValidationCheck:
    """Whether every skill in *needed* was activated before the first other tool call."""
    calls = trace.tool_calls if trace else []
    activated: set[str] = set()
    for call in calls:
        if call.name not in SKILL_TOOLS:
            break
        if call.name == "ActivateSkill":
            activated.add(str(call.args.get("skill", "")))
    missing = sorted(needed - activated)
    if not calls:
        message = "no tool calls"
    elif missing:
        message = f"started without {', '.join(missing)}"
    else:
        message = f"activated {', '.join(sorted(needed))} before the first other call"
    return ValidationCheck(name=SKILLS_FIRST_CHECK, passed=bool(calls) and not missing, message=message)


def read_trial_responses(output_dir: Path) -> list[dict] | None:
    """The trial's own model responses, in order, or ``None`` when no history was found.

    The evaluator writes the session's history to ``history/`` beside the
    workdir. Seeded entries are dropped by their timestamp.
    """
    files = sorted((output_dir.parent / "history").glob("*.json"))
    if not files:
        return None
    try:
        data = json.loads(files[0].read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    if not isinstance(data, list):
        return None
    return [m for m in data if isinstance(m, dict) and m.get("kind") == "response" and _is_trial_entry(m)]


def _is_trial_entry(message: dict) -> bool:
    stamp = message.get("timestamp")
    if not isinstance(stamp, str):
        return True
    try:
        when = datetime.fromisoformat(stamp.replace("Z", "+00:00"))
    except ValueError:
        return True
    if when.tzinfo is None:
        when = when.replace(tzinfo=timezone.utc)
    return when >= _SEED_END
