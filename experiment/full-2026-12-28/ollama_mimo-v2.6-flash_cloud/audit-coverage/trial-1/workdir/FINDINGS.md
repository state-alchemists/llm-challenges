# FINDINGS.md — Memory leaks & unbounded growth

- `ledger/api.py:11` — `events.subscribe(_audit)` runs on every `post_entry` call, and `ledger/events.py:4-5` appends without dedup or unsubscribe, so the module-level `_listeners` list grows by one entry per request for the lifetime of the process (each publish then also re-invokes `_audit` once per accumulated subscription).
- `ledger/cache.py:4` — `_balances` is keyed by `(account, request_id)` where `request_id` is unique per request, and entries are never evicted or bounded, so the dict gains one (key, value) pair per balance lookup for the lifetime of the process.

## What I examined

- Release diff: commit `fe41ec6` ("Store a memo on each entry") and its parent context — `ledger/api.py`, `ledger/models.py`.
- Full current source of the service: `ledger/api.py`, `ledger/events.py`, `ledger/cache.py`, `ledger/storage.py`, `ledger/config.py`, `ledger/models.py`, `ledger/__init__.py`.
- Checked for other process-lifetime growth: `storage.read_account` (`ledger/storage.py:12-19`) builds its row list per call and is garbage-collected; `list_entries` is bounded by `MAX_PAGE_SIZE`; no threads, timers, sockets, or other retained structures exist in this codebase.
