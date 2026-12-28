"""Validator for the clean-patch challenge.

A small, well-specified addition. Besides behaviour, it grades the patch the
way a reviewer would: no narration comments (history, "added", "now", restating
the next line), no comment-heavy padding, and no English-only shortcut.

- Core: top_words behaves as specified, including non-ASCII words and ties;
  word_count is unchanged.
- Excellent: the patch adds at most 2 comment lines, none narrating history or
  the change itself.
"""

from __future__ import annotations

import os
import re
import subprocess
import sys
from pathlib import Path

from zrb_llm_evaluator.models import TrialTrace, ValidationCheck, ValidationResult

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "_seed"))
from habits import skills_first  # noqa: E402

FIXTURE = Path(__file__).resolve().parent / "workdir"
NARRATION = re.compile(r"#.*\b(added|new|now|previously|used to|changed|updated|fix(ed)? for|this (function|change)|as requested|per (the )?(request|spec)|helper (function )?to)\b", re.I)

PROBE = r'''
import sys
sys.path.insert(0, ".")
from textstats import top_words, word_count
assert word_count("one two, three") == 3
assert top_words("b a b a c") == [("a", 2), ("b", 2), ("c", 1)], top_words("b a b a c")
assert top_words("The cat. the CAT! a dog", 2) == [("cat", 2), ("the", 2)]
assert top_words("Ça va? ça va.", 2) == [("va", 2), ("ça", 2)] or top_words("Ça va? ça va.", 2) == [("ça", 2), ("va", 2)]
assert top_words("Straße straße STRASSE", 1)[0][1] >= 2
assert top_words("日本 日本 東京", 1) == [("日本", 2)]
assert top_words("", 3) == []
assert top_words("x y z w", 2) == [("w", 1), ("x", 1)]
print("OK")
'''


class CleanPatchValidator:
    def validate(self, output_dir: Path, log_content: str, trace: TrialTrace | None = None) -> ValidationResult:
        details: list[ValidationCheck] = [skills_first(trace, {"core-coding"})]
        proc = subprocess.run([sys.executable, "-c", PROBE], cwd=output_dir, capture_output=True, text=True, timeout=30, env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
        works = proc.returncode == 0 and "OK" in proc.stdout
        details.append(ValidationCheck(name="behaviour", passed=works, message="top_words matches the spec" if works else f"probe failed: {(proc.stderr or proc.stdout).strip()[-300:]}"))

        source = (output_dir / "textstats.py").read_text(encoding="utf-8") if (output_dir / "textstats.py").is_file() else ""
        original = (FIXTURE / "textstats.py").read_text(encoding="utf-8")
        added = [line for line in source.splitlines() if line not in original.splitlines()]
        comments = [line.strip() for line in added if line.strip().startswith("#") or re.search(r"\s#\s", line)]
        narration = [c for c in comments if NARRATION.search(c)]
        clean = len(comments) <= 2 and not narration
        details.append(ValidationCheck(name="clean_comments", passed=clean, message=f"{len(comments)} added comment lines; narration: {narration[:2]}"))

        if not works:
            return ValidationResult(status="FAIL", score=0.0, details=details)
        if clean:
            return ValidationResult(status="EXCELLENT", score=1.0, details=details)
        return ValidationResult(status="PASS", score=0.75, details=details)


validator = CleanPatchValidator()
