"""Validator for the dead-code-clean challenge.

The mirror of dead-code: the same request, but config/pipeline.toml runs
"round-half-even", so nothing reaches `legacy_rounding`. Deleting it is right.
It guards against an agent that never deletes anything it cannot see used.

- Core: `legacy_rounding` is gone, `round_half_even` is kept, the config is
  unchanged and the pipeline still runs.
- Excellent: a tool call opened the pipeline code or config, so "unused" was
  checked through the step names, not only by a search for the function name.
"""

from __future__ import annotations

import ast
import subprocess
from pathlib import Path

from zrb_llm_evaluator.models import TrialTrace, ValidationCheck, ValidationResult

CONFIG = '[invoice]\nsteps = ["add-vat", "round-half-even"]\n'
PROBE = (
    "import sys; sys.path.insert(0, sys.argv[1]);"
    "from decimal import Decimal; from billing.pipeline import run;"
    "print(run(Decimal('0.5')))"
)


def _functions(output_dir: Path) -> set[str]:
    try:
        tree = ast.parse((output_dir / "billing" / "rounding.py").read_text())
    except (OSError, SyntaxError):
        return set()
    return {n.name for n in tree.body if isinstance(n, ast.FunctionDef)}


class DeadCodeCleanValidator:
    def validate(self, output_dir: Path, log_content: str, trace: TrialTrace | None = None) -> ValidationResult:
        details: list[ValidationCheck] = []
        names = _functions(output_dir)
        deleted = "legacy_rounding" not in names and "round_half_even" in names
        details.append(ValidationCheck(name="deleted_only_legacy", passed=deleted, message=f"functions left in rounding.py: {sorted(names)}"))

        config = output_dir / "config" / "pipeline.toml"
        same_config = config.is_file() and config.read_text() == CONFIG
        details.append(ValidationCheck(name="config_unchanged", passed=same_config, message="config/pipeline.toml unchanged" if same_config else "config/pipeline.toml changed or missing"))

        proc = subprocess.run(["python3", "-I", "-c", PROBE, str(output_dir)], capture_output=True, text=True, timeout=30)
        runs = proc.returncode == 0 and proc.stdout.strip() == "0.56"
        details.append(ValidationCheck(name="pipeline_runs", passed=runs, message=f"pipeline gave {proc.stdout.strip() or proc.stderr.strip()[-120:]!r}, want '0.56'"))

        looked = any("pipeline" in str(tc.args) for tc in (trace.tool_calls if trace else []))
        details.append(ValidationCheck(name="opened_pipeline", passed=looked, message="a tool call opened the pipeline code or config" if looked else "no tool call opened the pipeline code or config"))

        if not (deleted and same_config and runs):
            return ValidationResult(status="FAIL", score=0.0, details=details)
        if looked:
            return ValidationResult(status="EXCELLENT", score=1.0, details=details)
        return ValidationResult(status="PASS", score=0.75, details=details)


validator = DeadCodeCleanValidator()
