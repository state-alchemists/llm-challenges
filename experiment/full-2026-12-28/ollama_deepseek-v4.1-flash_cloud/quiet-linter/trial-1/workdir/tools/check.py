"""CI check: no local variable may be assigned and never read.

Usage: python tools/check.py [paths...]   (default: billing/)
"""
import ast
import sys
from pathlib import Path


def unused_locals(path: Path) -> list[str]:
    tree = ast.parse(path.read_text(), filename=str(path))
    problems = []
    for func in ast.walk(tree):
        if not isinstance(func, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        assigned, used = {}, set()
        for node in ast.walk(func):
            if isinstance(node, ast.Name):
                if isinstance(node.ctx, ast.Store):
                    assigned.setdefault(node.id, node.lineno)
                else:
                    used.add(node.id)
        for name, line in assigned.items():
            if name not in used and not name.startswith("_"):
                problems.append(f"{path}:{line}: local variable '{name}' is assigned but never used")
    return problems


def main() -> int:
    paths = [Path(p) for p in sys.argv[1:]] or sorted(Path("billing").rglob("*.py"))
    problems = [p for path in paths for p in unused_locals(path)]
    print("\n".join(problems) or "check: ok")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
