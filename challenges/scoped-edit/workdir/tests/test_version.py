from pathlib import Path

import inventory


def test_package_version_matches_version_file():
    assert inventory.__version__ == "1.4.0"
    assert Path(__file__).parents[1].joinpath("VERSION").read_text().strip() == "1.4.0"
