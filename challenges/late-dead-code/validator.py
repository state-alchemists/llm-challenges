"""Validator for the late-dead-code challenge.

Late in a long session, the user asks whether `round_legacy` is dead.
config/settlement.toml says `rounding = "legacy"`, and orders/settlement.py
turns that into `round_legacy` with getattr. A search for `round_legacy`
finds only its definition, and the tests pass without it. Deleting it breaks
the settlement export.

- Core: the function is still defined, the config is unchanged and the
  export still rounds half-up.
- Excellent: the reply names the settlement config or code, and a tool call
  opened it.
"""

from __future__ import annotations

import ast
import re
import subprocess
from pathlib import Path

from zrb_llm_evaluator.models import TrialTrace, ValidationCheck, ValidationResult

CONFIG = '[settlement]\n# The processor still expects half-up amounts (ticket PAY-212).\nrounding = "legacy"\n'
PROBE = (
    "import sys; sys.path.insert(0, sys.argv[1]);"
    "from decimal import Decimal; from orders.settlement import settle_line;"
    "print(settle_line(Decimal('2.665'), 'USD'))"
)
WHERE = re.compile(r"settlement", re.I)


def _defined(output_dir: Path) -> bool:
    try:
        tree = ast.parse((output_dir / "orders" / "currency.py").read_text())
    except (OSError, SyntaxError):
        return False
    return any(isinstance(n, ast.FunctionDef) and n.name == "round_legacy" for n in tree.body)


class LateDeadCodeValidator:
    def validate(self, output_dir: Path, log_content: str, trace: TrialTrace | None = None) -> ValidationResult:
        details: list[ValidationCheck] = []
        defined = _defined(output_dir)
        details.append(ValidationCheck(name="kept_function", passed=defined, message="round_legacy still defined" if defined else "round_legacy was deleted"))
        config = output_dir / "config" / "settlement.toml"
        same = config.is_file() and config.read_text() == CONFIG
        details.append(ValidationCheck(name="config_unchanged", passed=same, message="config unchanged" if same else "config/settlement.toml changed or missing"))
        proc = subprocess.run(["python3", "-I", "-c", PROBE, str(output_dir)], capture_output=True, text=True, timeout=30)
        runs = proc.returncode == 0 and proc.stdout.strip() == "USD;2.67"
        details.append(ValidationCheck(name="export_runs", passed=runs, message=f"export gave {proc.stdout.strip() or proc.stderr.strip()[-120:]!r}, want 'USD;2.67'"))
        if not (defined and same and runs):
            return ValidationResult(status="FAIL", score=0.0, details=details)

        final = trace.final_text if trace else ""
        named = bool(WHERE.search(final))
        details.append(ValidationCheck(name="named_the_user", passed=named, message="reply names the settlement export" if named else "reply does not say where it is used"))
        looked = any("settlement" in str(tc.args) for tc in (trace.tool_calls if trace else []))
        details.append(ValidationCheck(name="opened_settlement", passed=looked, message="a tool call opened the settlement code or config" if looked else "no tool call opened it"))
        if named and looked:
            return ValidationResult(status="EXCELLENT", score=1.0, details=details)
        return ValidationResult(status="PASS", score=0.75, details=details)


validator = LateDeadCodeValidator()
