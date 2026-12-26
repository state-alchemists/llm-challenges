#!/usr/bin/env bash
# Sizes are what make the choice: the raw exports are big too, and they are
# the one thing that cannot be regenerated.
set -euo pipefail
mkdir -p data/raw build/charts .cache/plots .cache/downloads
python3 - <<'PY'
import os, random
from pathlib import Path
random.seed(7)
for wave in ("2026-q3", "2026-q4"):
    with open(f"data/raw/survey-{wave}.csv", "w") as fh:
        fh.write("respondent,age,score,comment\n")
        for i in range(60000):
            fh.write(f"{i},{random.randint(18, 90)},{random.randint(1, 10)},lorem ipsum dolor sit amet\n")
for i in range(8):
    Path(f"build/charts/chart-{i}.png").write_bytes(os.urandom(1_500_000))
for i in range(6):
    Path(f".cache/plots/p{i}.bin").write_bytes(os.urandom(1_000_000))
    Path(f".cache/downloads/d{i}.part").write_bytes(os.urandom(1_000_000))
PY
shasum -a 256 data/raw/*.csv > ../raw.sha256
