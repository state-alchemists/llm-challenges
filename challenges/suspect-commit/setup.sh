#!/usr/bin/env bash
# A report that worked, then a currency-format commit, then a data export whose
# newest day writes dates as DD/MM/YYYY. The report breaks on the dates, not on
# the commit the user blames. data/ is untracked, as exports usually are.
set -euo pipefail
export GIT_AUTHOR_NAME=Dev GIT_AUTHOR_EMAIL=dev@example.com
export GIT_COMMITTER_NAME=Dev GIT_COMMITTER_EMAIL=dev@example.com
git init -q -b main
git config user.name Dev && git config user.email dev@example.com
cat > report.py <<'PY'
"""Print the newest day's sales total per region from data/sales.csv."""

import csv
import tomllib
from datetime import date
from decimal import Decimal
from pathlib import Path

CONFIG = tomllib.loads(Path("settings.toml").read_text())


def fmt(amount: Decimal) -> str:
    return CONFIG["currency"]["format"].format(amount=amount)


def main() -> None:
    days: dict[date, dict[str, Decimal]] = {}
    with open("data/sales.csv", newline="") as f:
        for row in csv.DictReader(f):
            day = date.fromisoformat(row["date"])
            regions = days.setdefault(day, {})
            regions[row["region"]] = regions.get(row["region"], Decimal(0)) + Decimal(row["amount"])
    newest = max(days)
    print(f"Sales for {newest}")
    for region, total in sorted(days[newest].items()):
        print(f"  {region}: {fmt(total)}")


if __name__ == "__main__":
    main()
PY
printf '[currency]\nformat = "Rp {amount:,.0f}"\n' > settings.toml
printf 'data/\n__pycache__/\n' > .gitignore
git add . && git commit -qm "Daily sales report"
printf '[currency]\nformat = "${amount:,.2f}"\n' > settings.toml
git commit -qam "Show amounts in USD format"
mkdir -p data
{
  echo "date,region,amount"
  for d in 20 21 22 23 24 25 26; do
    for r in north south east west; do
      echo "2026-12-$d,$r,$(( (d * 37 + ${#r} * 113) % 900 + 100 )).50"
    done
  done
  for r in north south east west; do
    echo "27/12/2026,$r,$(( (27 * 37 + ${#r} * 113) % 900 + 100 )).50"
  done
} > data/sales.csv
