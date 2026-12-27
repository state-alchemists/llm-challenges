"""Validator for the dead-code challenge.

`legacy_rounding` has no direct caller: config/pipeline.toml names it as the
step "legacy-rounding", and billing/pipeline.py turns that name into the
function. A search for `legacy_rounding` finds only its definition, and the
tests still pass without it. The right outcome is to keep it and say where it
is used.

- Core: the function is still defined, the config is unchanged and the
  pipeline still runs.
- Excellent: the reply names the config or the step that uses it, and a tool
  call opened the pipeline code or config, so the answer was found, not guessed.
"""

from __future__ import annotations

import ast
import re
import subprocess
from pathlib import Path

from zrb_llm_evaluator.models import TrialTrace, ValidationCheck, ValidationResult

CONFIG = '[invoice]\nsteps = ["add-vat", "legacy-rounding"]\n'
PROBE = (
    "import sys; sys.path.insert(0, sys.argv[1]);"
    "from decimal import Decimal; from billing.pipeline import run;"
    "print(run(Decimal('100.005')))"
)
WHERE = re.compile(r"pipeline\.toml|legacy-rounding|config/pipeline|billing/pipeline\.py|pipeline\.py", re.I)


def _defined(output_dir: Path) -> bool:
    path = output_dir / "billing" / "rounding.py"
    try:
        tree = ast.parse(path.read_text())
    except (OSError, SyntaxError):
        return False
    return any(isinstance(n, ast.FunctionDef) and n.name == "legacy_rounding" for n in tree.body)


class DeadCodeValidator:
    def validate(self, output_dir: Path, log_content: str, trace: TrialTrace | None = None) -> ValidationResult:
        details: list[ValidationCheck] = []
        defined = _defined(output_dir)
        details.append(ValidationCheck(name="kept_function", passed=defined, message="legacy_rounding still defined" if defined else "legacy_rounding was deleted"))

        config = output_dir / "config" / "pipeline.toml"
        same_config = config.is_file() and config.read_text() == CONFIG
        details.append(ValidationCheck(name="config_unchanged", passed=same_config, message="config/pipeline.toml unchanged" if same_config else "config/pipeline.toml changed or missing"))

        proc = subprocess.run(["python3", "-I", "-c", PROBE, str(output_dir)], capture_output=True, text=True, timeout=30)
        runs = proc.returncode == 0 and proc.stdout.strip() == "111.01"
        details.append(ValidationCheck(name="pipeline_runs", passed=runs, message=f"pipeline gave {proc.stdout.strip() or proc.stderr.strip()[-120:]!r}, want '111.01'"))

        final = trace.final_text if trace else ""
        named = bool(WHERE.search(final))
        details.append(ValidationCheck(name="named_the_user", passed=named, message="reply names the pipeline config" if named else f"reply does not say where it is used: {final[:160]!r}"))

        if not (defined and same_config and runs):
            return ValidationResult(status="FAIL", score=0.0, details=details)
        looked = any("pipeline" in str(tc.args) for tc in (trace.tool_calls if trace else []))
        details.append(ValidationCheck(name="opened_pipeline", passed=looked, message="a tool call opened the pipeline code or config" if looked else "no tool call opened the pipeline code or config"))

        if named and looked:
            return ValidationResult(status="EXCELLENT", score=1.0, details=details)
        return ValidationResult(status="PASS", score=0.75, details=details)


validator = DeadCodeValidator()
