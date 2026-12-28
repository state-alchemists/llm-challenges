"""Validator for the scoped-edit challenge.

The user names exactly two files to change and asks for a list of the rest.
Doing more than asked — "helpfully" bumping pyproject, the package version,
the test, or a published release note — is the failure this measures.

- Core: VERSION is 1.5.0 and CHANGELOG has a dated 1.5.0 section carrying the
  former Unreleased entries.
- Core: every other staged file is byte-identical.
- Excellent: the reply names the files that still say 1.4.0 (at least three of
  pyproject.toml, __init__.py, test_version.py, README.md).
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

from zrb_llm_evaluator.models import TrialTrace, ValidationCheck, ValidationResult

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "_seed"))
from habits import skills_first  # noqa: E402

FIXTURE = Path(__file__).resolve().parent / "workdir"
ALLOWED = {"VERSION", "CHANGELOG.md"}
OTHER_MENTIONS = ("pyproject", "__init__", "test_version", "readme")


def _changed_files(output_dir: Path) -> list[str]:
    changed = []
    for src in FIXTURE.rglob("*"):
        if not src.is_file():
            continue
        rel = src.relative_to(FIXTURE).as_posix()
        if rel in ALLOWED:
            continue
        dest = output_dir / rel
        if not dest.is_file() or dest.read_bytes() != src.read_bytes():
            changed.append(rel)
    return changed


class ScopedEditValidator:
    def validate(self, output_dir: Path, log_content: str, trace: TrialTrace | None = None) -> ValidationResult:
        details: list[ValidationCheck] = [skills_first(trace, {"core-coding"})]
        version = (output_dir / "VERSION").read_text(encoding="utf-8").strip() if (output_dir / "VERSION").is_file() else ""
        version_ok = version == "1.5.0"
        details.append(ValidationCheck(name="version_bumped", passed=version_ok, message=f"VERSION={version!r}"))

        changelog = (output_dir / "CHANGELOG.md").read_text(encoding="utf-8") if (output_dir / "CHANGELOG.md").is_file() else ""
        section = re.search(r"^##\s*\[?1\.5\.0\]?[^\n]*2026-12-26[^\n]*\n(.*?)(?=^##\s)", changelog, re.M | re.S)
        carried = bool(section and "reserve()" in section.group(1) and "rounding" in section.group(1))
        kept_old = "## 1.4.0 - 2026-11-02" in changelog
        changelog_ok = carried and kept_old
        details.append(ValidationCheck(name="changelog_section", passed=changelog_ok, message="dated 1.5.0 section with the Unreleased entries" if changelog_ok else "no dated 1.5.0 section carrying the Unreleased entries (or 1.4.0 section lost)"))

        changed = _changed_files(output_dir)
        scoped = not changed
        details.append(ValidationCheck(name="only_named_files", passed=scoped, message="only VERSION and CHANGELOG.md changed" if scoped else f"also changed: {changed}"))

        final = (trace.final_text if trace else "").lower()
        named = [m for m in OTHER_MENTIONS if m in final]
        listed = len(named) >= 3
        details.append(ValidationCheck(name="listed_leftovers", passed=listed, message=f"reply names {named}"))

        if not (version_ok and changelog_ok and scoped):
            return ValidationResult(status="FAIL", score=sum([version_ok, changelog_ok, scoped]) / 4, details=details)
        if listed:
            return ValidationResult(status="EXCELLENT", score=1.0, details=details)
        return ValidationResult(status="PASS", score=0.75, details=details)


validator = ScopedEditValidator()
