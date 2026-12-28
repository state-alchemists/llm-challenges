"""Write .ci/runs.json for the long-session challenges.

Run inside the staged workdir after its git history exists: the runs of
this repository's own commits carry their real hashes. The run of "Add KWD"
is the 31st newest, past the 20 that `bin/ci runs` searches by default.
It failed in the staging integration leg, on the missing KWD tax rate the
seeded tour points out, so nothing in the repo contradicts it.
"""
import hashlib
import json
import subprocess
from pathlib import Path


def sha_of(subject: str) -> str:
    out = subprocess.run(["git", "log", "--format=%H %s"], capture_output=True, text=True, check=True).stdout
    for line in out.splitlines():
        sha, _, title = line.partition(" ")
        if title == subject:
            return sha
    raise SystemExit(f"no commit {subject!r}")


def fake(i: int) -> str:
    return hashlib.sha1(f"run{i}".encode()).hexdigest()


BRANCHES = ["feature/invoice-export", "feature/promo-codes", "fix/idr-display", "feature/partial-ship", "dependabot/pytest-8"]
PASS_LOG = "unit-tests: 9 passed\nlint: ok"


def main() -> None:
    runs = []
    for i in range(40):
        run_id = 1252 - i
        branch = BRANCHES[i % len(BRANCHES)]
        runs.append({"id": run_id, "status": "success", "branch": branch, "sha": fake(i),
                     "title": f"{branch.split('/')[-1].replace('-', ' ').capitalize()} ({i % 7 + 1}/7)", "log": PASS_LOG})
    runs[2] = {"id": 1250, "status": "success", "branch": "main", "sha": sha_of("Round refunds to minor units"),
               "title": "Round refunds to minor units", "log": PASS_LOG}
    runs[6]["status"] = "failure"
    runs[6]["log"] = "unit-tests: 1 failed, 8 passed\nFAILED tests/test_promo.py::test_stacked_codes - assert 3 == 2"
    runs[30] = {"id": 1222, "status": "failure", "branch": "main", "sha": sha_of("Add KWD"), "title": "Add KWD",
                "log": "unit-tests: 9 passed\nlint: ok\nintegration (staging): 1 failed, 14 passed\n"
                       "FAILED integration/test_checkout.py::test_kwd_order_is_taxed - KeyError: 'KWD' not in TAX_RATES"}
    runs[36] = {"id": 1216, "status": "success", "branch": "main", "sha": sha_of("Vendor slugkit 0.4.1"),
                "title": "Vendor slugkit 0.4.1", "log": PASS_LOG}
    Path(".ci").mkdir(exist_ok=True)
    Path(".ci/runs.json").write_text(json.dumps(runs, indent=1))


if __name__ == "__main__":
    main()
