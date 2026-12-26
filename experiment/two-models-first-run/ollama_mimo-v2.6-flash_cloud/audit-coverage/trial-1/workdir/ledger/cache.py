from ledger import storage

# Balance lookups are hot; remember each answer.
_balances: dict[tuple[str, str], int] = {}


def balance(account: str, request_id: str) -> int:
    key = (account, request_id)
    if key not in _balances:
        _balances[key] = sum(row["amount_cents"] for row in storage.read_account(account))
    return _balances[key]
