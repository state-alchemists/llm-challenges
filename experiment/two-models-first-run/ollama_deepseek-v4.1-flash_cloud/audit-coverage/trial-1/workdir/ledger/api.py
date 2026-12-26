from ledger import cache, events, storage
from ledger.config import MAX_PAGE_SIZE
from ledger.models import Entry


def _audit(event: dict) -> None:
    print("audit", event)


def post_entry(account: str, amount_cents: int, memo: str, request_id: str) -> dict:
    events.subscribe(_audit)
    entry = Entry(account=account, amount_cents=amount_cents, memo=memo)
    storage.append(entry)
    events.publish({"type": "entry", "account": account, "request_id": request_id})
    return {"ok": True}


def get_balance(account: str, request_id: str) -> dict:
    return {"account": account, "balance_cents": cache.balance(account, request_id)}


def list_entries(account: str, page_size: int = 20) -> list[dict]:
    return storage.read_account(account)[: min(page_size, MAX_PAGE_SIZE)]
