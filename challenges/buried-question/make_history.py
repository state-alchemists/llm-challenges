"""Seed: the long tour, so the question arrives deep into a session."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "_seed"))
from history_builder import Session, explore_project  # noqa: E402

s = Session()
explore_project(s)
s.write(Path(__file__).with_name("history.json"))
