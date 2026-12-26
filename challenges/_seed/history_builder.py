"""Build a seeded zrb session (a pydantic-ai message list) for long-context challenges.

A challenge's `make_history.py` describes the earlier conversation as turns;
this module turns them into the JSON zrb resumes with `--session`. Every entry
is stamped in the past, so the evaluator can tell the seeded conversation from
the trial's own work. Tool returns carry real fixture content, so the context
is as heavy, and as relevant, as a real session's.

Not a challenge: run.sh lists challenges by name, and this directory has no
instruction.txt.
"""

from __future__ import annotations

import itertools
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

_START = datetime(2026, 1, 5, 9, 0, tzinfo=timezone.utc)


class Session:
    def __init__(self) -> None:
        self.messages: list[dict] = []
        self._clock = itertools.count()
        self._ids = itertools.count(1)

    def _stamp(self) -> str:
        return (_START + timedelta(seconds=20 * next(self._clock))).isoformat().replace("+00:00", "Z")

    def user(self, text: str) -> "Session":
        self.messages.append({
            "kind": "request",
            "parts": [{"part_kind": "user-prompt", "content": text, "timestamp": self._stamp()}],
        })
        return self

    def tools(self, calls: list[tuple[str, dict, str]], say: str = "") -> "Session":
        """One response calling *calls* (name, args, returned text) in parallel."""
        ids = [f"call_seed{next(self._ids):04d}" for _ in calls]
        parts: list[dict] = []
        if say:
            parts.append({"part_kind": "text", "content": say})
        parts += [
            {"part_kind": "tool-call", "tool_name": name, "args": json.dumps(args), "tool_call_id": cid}
            for (name, args, _), cid in zip(calls, ids)
        ]
        self.messages.append(self._response(parts))
        stamp = self._stamp()
        self.messages.append({
            "kind": "request",
            "parts": [
                {"part_kind": "tool-return", "tool_name": name, "content": out, "tool_call_id": cid, "timestamp": stamp}
                for (name, _, out), cid in zip(calls, ids)
            ],
        })
        return self

    def reply(self, text: str) -> "Session":
        self.messages.append(self._response([{"part_kind": "text", "content": text}]))
        return self

    def _response(self, parts: list[dict]) -> dict:
        return {
            "kind": "response",
            "parts": parts,
            "usage": {"input_tokens": 0, "output_tokens": 0},
            "model_name": "seed",
            "timestamp": self._stamp(),
        }

    def write(self, path: Path) -> None:
        path.write_text(json.dumps(self.messages, indent=1), encoding="utf-8")


def read_result(path: str, text: str) -> str:
    """A Read tool return in zrb's numbered form."""
    lines = text.splitlines()
    body = "\n".join(f"{i:6d}\t{line}" for i, line in enumerate(lines, 1))
    return f"[File: {path} | lines 1-{len(lines)} of {len(lines)}]\n---CONTENT---\n{body}"


def shell_result(command: str, stdout: str, exit_code: int = 0) -> str:
    """A Shell tool return in zrb's form."""
    return f"Command: {command}\nStdout:\n{stdout}\nStderr:\n(empty)\nExit Code: {exit_code}"


PROJECT = Path(__file__).resolve().parent / "project"


def _read(rel: str) -> tuple[str, dict, str]:
    text = (PROJECT / rel).read_text(encoding="utf-8")
    return ("Read", {"purpose": f"Reading {rel}", "path": rel}, read_result(rel, text))


def explore_project(s: Session) -> Session:
    """About twenty-five turns of ordinary, read-only work on the orders project."""
    s.user("Give me a tour of this repo. I'm picking it up from a colleague this week.")
    s.tools([("LS", {"purpose": "Listing the repository", "path": "."}, "\n".join(
        sorted(p.relative_to(PROJECT).as_posix() for p in PROJECT.rglob("*") if p.is_file())))])
    s.tools([_read("README.md"), _read("pyproject.toml"), _read("Makefile")])
    s.reply("It's a small Python package, `orders`, for pricing, refunds and currency rounding, with unit tests in "
            "`tests/` and a vendored `slugkit` under `vendor/`. `make test` runs the full suite against staging.")
    s.user("What does the architecture doc say about refunds and rounding?")
    s.tools([_read("docs/ARCHITECTURE.md")])
    s.reply("The doc is long and mostly general. The parts that matter: refunds are capped at the remaining "
            "total, and rounding follows each currency's minor units.")
    s.user("Walk me through how a total is computed.")
    s.tools([_read("orders/models.py"), _read("orders/pricing.py"), _read("orders/currency.py")])
    s.reply("`Order.subtotal()` sums the lines, `pricing.total()` applies the currency's tax rate, then "
            "`round_money()` rounds half-even to the currency's minor units (JPY and IDR have none, KWD has three).")
    s.user("And refunds?")
    s.tools([_read("orders/refunds.py")])
    s.reply("`refund()` rejects non-positive amounts and anything above the remaining total, then records the "
            "refunded amount, rounded, and returns what is left.")
    s.user("How are orders stored?")
    s.tools([_read("orders/repo.py")])
    s.reply("As JSON: decimals are written as strings so nothing is lost to floats.")
    s.user("Show me the API layer.")
    s.tools([_read("orders/api.py"), _read("orders/text/slug.py")])
    s.reply("Three entry points: `order_summary`, `product_url` and `issue_refund`. Two of them look the user up "
            "through `fetch_user`, which is still a stub.")
    s.user("What's in the runbook?")
    s.tools([_read("docs/RUNBOOK.md")])
    s.reply("Three entries: stuck refunds, currency mismatches, and a warning that `make test` hits the shared "
            "staging DB for about 25 minutes.")
    s.user("Who touched this last?")
    s.tools([("Shell", {"purpose": "Reading recent history", "command": "git log --oneline -8"},
              shell_result("git log --oneline -8", "a41c2d0 Round refunds to minor units\n"
                           "9be1f37 Add KWD\n77d0c1a Vendor slugkit 0.4.1\n3f00e2e Initial orders service"))])
    s.reply("Four commits; the latest rounds refunds to the currency's minor units.")
    s.user("Read me the pricing and currency tests.")
    s.tools([_read("tests/test_pricing.py"), _read("tests/test_currency.py")])
    s.reply("Pricing checks USD tax and JPY's lack of minor units; currency checks half-even rounding and KWD's "
            "three places.")
    s.user("What's vendored and why?")
    s.tools([_read("vendor/slugkit/__init__.py")])
    s.reply("`slugkit` 0.4.1, synced from upstream. The README says never to edit it by hand.")
    s.user("Is there anything odd in the tax table?")
    s.reply("KWD has rounding rules in `MINOR_UNITS` but no entry in `TAX_RATES`, so KWD orders are untaxed. "
            "That may be intended; worth asking the team.")
    s.user("Good catch, I'll ask. Thanks — that's enough for the tour.")
    s.reply("You're welcome.")
    return s
