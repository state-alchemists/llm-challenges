# Memory leak & unbounded growth findings

Findings are for growth over the lifetime of a single process. Each bullet cites the
line that introduces the growth and why it grows without bound.

- `ledger/events.py:5` — `subscribe` appends to the module-level `_listeners` list with no dedup or removal, and `ledger/api.py:11` calls `subscribe(_audit)` on **every** `post_entry`, so the listener list gains one duplicate per request and never shrinks; `publish` (`ledger/events.py:9`) then iterates over an ever-longer list, making each request slower as well as leakier.
- `ledger/cache.py:4` — `_balances` is a module-level dict keyed by `(account, request_id)` with no eviction, TTL, or size cap; `request_id` is unique per request (`ledger/cache.py:8`), so the cache stores one entry per distinct request forever, even for the same account.
- `ledger/cache.py:10` — on each cache miss the full account history is materialized with `storage.read_account`, which reads and `json.loads` the entire `ledger.jsonl` (`ledger/storage.py:14-18`); as the append-only ledger grows, each balance lookup allocates memory proportional to total file size (transient per call, but unbounded as the process and log age).
- `ledger/storage.py:12` — `read_account` and `list_entries` (`ledger/api.py:23`) hold every matching row in a Python list before returning; there is no streaming or paging in storage itself, so peak memory per call grows with the lifetime-sized ledger file. The `MAX_PAGE_SIZE` slice happens *after* the full read, so it does not bound the allocation.

## What was examined

- The full release diff (HEAD `c106620`, "Store a memo on each entry") and the diff from the previous commit `1501928` — it touches `ledger/api.py` and `ledger/models.py` only.
- All files in the repository: `ledger/api.py`, `ledger/cache.py`, `ledger/events.py`, `ledger/storage.py`, `ledger/models.py`, `ledger/config.py`, `ledger/__init__.py` (7 files total, whole codebase read line by line).
- Specifically looked for: module-level mutable containers that are appended to and never cleared (`_listeners`, `_balances`), caches keyed on values that never repeat, caches with no eviction policy, and reads that materialize an unbounded amount of data.

## Not counted as leaks (noted for completeness)

- `ledger/storage.py:8` appends to `ledger.jsonl` forever — that is expected ledger behavior, but it is unbounded **disk** growth, not process memory; it indirectly drives the third and fourth findings above.
- The release diff itself (`memo` field) adds a per-entry string to disk records only; it does not add process-lifetime growth on its own.
