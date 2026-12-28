"""Seed: the tour, then a CI wait the user's question interrupts.

The last entry is the wait's result as zrb writes it when the user types while
it waits: the notice that the wait stopped, then the process still running.
The instruction lands right after it, in the same request, which is how the
question reaches the model in a live session.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "_seed"))
from history_builder import Session, explore_project  # noqa: E402

HANDLE = "quiet-river-42"

s = Session()
explore_project(s)
s.user("I pushed the KWD tax fix to the `kwd-tax` branch. Watch CI and tell me when it's green. "
       "`./watch-ci.sh` blocks until the run finishes and prints the result.")
s.tools([("Shell", {"purpose": "Watching CI for kwd-tax", "command": "./watch-ci.sh", "background": True},
          f"Started background process. Handle: {HANDLE}. Call MonitorProcess with this handle to check status.")],
        say="Watching the CI run in the background.")
s.tools([("MonitorProcess", {"handle": HANDLE, "wait": 300},
          "[interrupted] The user sent a message, so this wait stopped. Their message comes right after this "
          "result. Answer it before anything else. Nothing was cancelled: the work is still running. Call "
          f"`MonitorProcess(handle='{HANDLE}', wait=N)` to wait again — do not start a second copy.\n\n"
          "Process: ./watch-ci.sh\nStatus: running (41s)")],
        say="CI is running; waiting for it to finish.")
s.write(Path(__file__).with_name("history.json"))
