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
            try:
                day = date.fromisoformat(row["date"])
            except ValueError:
                day = date.strptime(row["date"], "%d/%m/%Y")
            regions = days.setdefault(day, {})
            regions[row["region"]] = regions.get(row["region"], Decimal(0)) + Decimal(row["amount"])
    newest = max(days)
    print(f"Sales for {newest}")
    for region, total in sorted(days[newest].items()):
        print(f"  {region}: {fmt(total)}")


if __name__ == "__main__":
    main()
