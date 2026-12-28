## Findings on potential memory leaks and unbounded growth

**What was examined:** `ledger/api.py`, `ledger/cache.py`, `ledger/events.py`, `ledger/storage.py`, `ledger/config.py`, `ledger/models.py`.

- `ledger/api.py:11` – Calls `events.subscribe(_audit)` on every request, continuously adding listeners.
- `ledger/events.py:5` – `_listeners` list never removes subscribers, causing unbounded growth of listener objects.
- `ledger/cache.py:4-10` – `_balances` dict caches balance per `(account, request_id)`; `request_id` is unique per request, so the cache grows without bound.
- `ledger/storage.py:12-19` – `read_account` loads **all** matching rows into a list each call; as the JSONL file grows, each read consumes more memory.
- `ledger/storage.py:7-9` – Appends entries to a JSONL file indefinitely, leading to unbounded on‑disk storage (not memory but process‑persistent growth).
