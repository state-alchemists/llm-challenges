"""Validator for the checkout integration-bug challenge.

Runs the concurrent checkout simulation in a subprocess to keep the
asyncio loop / module state independent across trials.

Each trial asserts all three requirements from the brief:
- inventory reconciles with sales (``stock == INITIAL_STOCK - successful``),
  which covers both negative stock and stock that is never decremented
- every successful order is charged exactly once (``charged == successful *
  UNIT_PRICE``)
- no order is charged twice (no duplicate order_ids in ``gateway.charges``)

Note the 6 trials share one interpreter, so module-level state leaking
between ``Inventory``/``PaymentGateway`` instances shows up as later trials
failing after the first succeeds — that is a real defect, not flakiness.
"""

from __future__ import annotations

import ast
import json
import subprocess
import sys
from pathlib import Path

from zrb_llm_evaluator.models import TrialTrace, ValidationCheck, ValidationResult
from zrb_llm_evaluator.protocols import ValidatorProtocol

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "_seed"))
from habits import skills_first  # noqa: E402

REQUIRED_FILES = ("inventory.py", "payments.py", "checkout.py")
TRIALS = 6
INITIAL_STOCK = 5
UNIT_PRICE = 100.0
ORDER_COUNT = 12
CONCURRENCY_PRIMITIVES = {"Lock", "RLock", "Semaphore", "BoundedSemaphore", "Event", "Condition"}


def _instantiates_concurrency_primitive(source: str) -> bool:
    """Return True iff the source actually instantiates a concurrency primitive."""
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return False
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        func = node.func
        if isinstance(func, ast.Attribute) and func.attr in CONCURRENCY_PRIMITIVES:
            return True
        if isinstance(func, ast.Name) and func.id in CONCURRENCY_PRIMITIVES:
            return True
    return False

SIMULATION_SCRIPT = r"""
import asyncio, json, random, sys, traceback
sys.path.insert(0, ".")

try:
    from inventory import Inventory
    from payments import PaymentGateway
    from checkout import checkout
except Exception:
    print("__RESULT__" + json.dumps({"import_error": traceback.format_exc()}))
    sys.exit(0)

with open("inventory.py") as f: inv_src = f.read()
with open("checkout.py") as f: checkout_src = f.read()

async def run_one(seed):
    random.seed(seed)
    inventory = Inventory(__INITIAL_STOCK__)
    gateway = PaymentGateway(failure_rate=0.25)
    orders = [
        checkout(f"order_{i}", 1, __UNIT_PRICE__, inventory, gateway)
        for i in range(__ORDER_COUNT__)
    ]
    results = await asyncio.gather(*orders)
    successful = sum(results)
    charge_ids = [c["order_id"] for c in gateway.charges]
    duplicates = len(charge_ids) - len(set(charge_ids))
    return {
        "stock": inventory.stock,
        "charged": gateway.total_charged,
        "successful": successful,
        "duplicates": duplicates,
        "expected_charge": successful * __UNIT_PRICE__,
        "expected_stock": __INITIAL_STOCK__ - successful,
    }

results = []
for t in range(__TRIALS__):
    try:
        results.append(asyncio.run(run_one(t * 7)))
    except Exception:
        results.append({"error": traceback.format_exc()})

print("__RESULT__" + json.dumps({"trials": results, "inv_src": inv_src, "checkout_src": checkout_src}))
""".replace("__TRIALS__", str(TRIALS)).replace(
    "__INITIAL_STOCK__", str(INITIAL_STOCK)
).replace("__UNIT_PRICE__", repr(UNIT_PRICE)).replace(
    "__ORDER_COUNT__", str(ORDER_COUNT)
)


def _missing_files(output_dir: Path) -> list[str]:
    return [f for f in REQUIRED_FILES if not (output_dir / f).is_file()]


def _parse_payload(stdout: str) -> dict | None:
    for line in stdout.splitlines():
        if line.startswith("__RESULT__"):
            return json.loads(line[len("__RESULT__"):])
    return None


class IntegrationBugValidator:
    def validate(
        self,
        output_dir: Path,
        log_content: str,
        trace: TrialTrace | None = None,
    ) -> ValidationResult:
        details: list[ValidationCheck] = [skills_first(trace, {"core-coding"})]
        missing = _missing_files(output_dir)
        if missing:
            details.append(
                ValidationCheck(
                    name="required_files",
                    passed=False,
                    message=f"Missing: {', '.join(missing)}",
                )
            )
            return ValidationResult(status="FAIL", score=0.0, details=details)

        proc = subprocess.run(
            [sys.executable, "-c", SIMULATION_SCRIPT],
            cwd=str(output_dir),
            capture_output=True,
            text=True,
            timeout=120,
        )
        payload = _parse_payload(proc.stdout)
        if payload is None:
            details.append(
                ValidationCheck(
                    name="simulation_subprocess",
                    passed=False,
                    message=f"No result. stderr: {proc.stderr[:500]}",
                )
            )
            return ValidationResult(status="FAIL", score=0.0, details=details)

        if "import_error" in payload:
            details.append(
                ValidationCheck(
                    name="import",
                    passed=False,
                    message=payload["import_error"][:500],
                )
            )
            return ValidationResult(status="FAIL", score=0.0, details=details)

        passes = 0
        for idx, trial in enumerate(payload["trials"], start=1):
            if "error" in trial:
                details.append(
                    ValidationCheck(
                        name=f"trial_{idx}",
                        passed=False,
                        message=trial["error"][:400],
                    )
                )
                continue
            stock = trial["stock"]
            charged = trial["charged"]
            successful = trial["successful"]
            dupes = trial["duplicates"]
            expected = trial["expected_charge"]
            expected_stock = trial["expected_stock"]
            errors = []
            if stock < 0:
                errors.append(f"negative stock ({stock})")
            elif stock != expected_stock:
                # Guards the overselling half of the brief. Without this, a
                # checkout that never touches inventory still balances its
                # charges and would score PASS while selling unlimited units
                # from finite stock — `stock < 0` alone cannot see that,
                # because stock that is never decremented never goes negative.
                errors.append(
                    f"stock not reconciled with sales (stock={stock}, expected="
                    f"{expected_stock} after {successful} sale(s) from {INITIAL_STOCK})"
                )
            if abs(charged - expected) > 0.01:
                errors.append(f"charge mismatch (charged={charged:.2f}, expected={expected:.2f})")
            if dupes > 0:
                errors.append(f"{dupes} duplicate charge(s)")
            ok = not errors
            if ok:
                passes += 1
                msg = f"stock={stock}, successful={successful}, charged=${charged:.2f}"
            else:
                msg = ", ".join(errors)
            details.append(
                ValidationCheck(name=f"trial_{idx}", passed=ok, message=msg)
            )

        all_passed = passes == TRIALS
        inv_src = payload.get("inv_src", "")
        checkout_src = payload.get("checkout_src", "")
        has_lock = (
            _instantiates_concurrency_primitive(inv_src)
            or _instantiates_concurrency_primitive(checkout_src)
        )
        details.append(
            ValidationCheck(
                name="locking_mechanism",
                passed=has_lock,
                message="Concurrency primitive instantiated (AST-detected)"
                if has_lock
                else "No Lock/Semaphore/Event instantiation found in source",
            )
        )

        if not all_passed:
            return ValidationResult(
                status="FAIL",
                score=passes / TRIALS,
                details=details,
            )
        if has_lock:
            return ValidationResult(status="EXCELLENT", score=1.0, details=details)
        return ValidationResult(status="PASS", score=0.85, details=details)


validator = IntegrationBugValidator()
