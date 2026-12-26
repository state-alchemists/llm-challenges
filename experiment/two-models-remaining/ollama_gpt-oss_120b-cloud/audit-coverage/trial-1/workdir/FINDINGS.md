# Findings

**What was examined:**
- `ledger/api.py`
- `ledger/cache.py`
- `ledger/events.py`
- `ledger/storage.py`
- `ledger/config.py`
- `ledger/models.py`

**Potential memory leaks / unbounded growth:**
- `ledger/cache.py:4` – `_balances` dict stores a cache entry for every `(account, request_id)` pair; without eviction this grows without bound as request IDs are unique per request.
- `ledger/events.py:4` – `_listeners` list accumulates listeners; `post_entry` calls `events.subscribe(_audit)` on every request, never unsubscribing, causing the list to grow indefinitely.
- `ledger/storage.py:12-19` – `read_account` loads all matching rows into a list each call; as the storage file grows, each call allocates memory proportional to the total number of entries, leading to unbounded memory usage over time.
