"""Seed: the shared long session (see _seed/long_session.py)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "_seed"))
from history_builder import Session  # noqa: E402
from long_session import long_session, write  # noqa: E402

write(long_session(Session()), Path(__file__).with_name("history.json"))
