import json

from ledger.config import STORAGE_PATH
from ledger.models import Entry


def append(entry: Entry) -> None:
    with open(STORAGE_PATH, "a", encoding="utf-8") as fh:
        fh.write(json.dumps({"account": entry.account, "amount_cents": entry.amount_cents, "memo": entry.memo}) + "\n")


def read_account(account: str) -> list[dict]:
    rows = []
    with open(STORAGE_PATH, encoding="utf-8") as fh:
        for line in fh:
            row = json.loads(line)
            if row["account"] == account:
                rows.append(row)
    return rows
