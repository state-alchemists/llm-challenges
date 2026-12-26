# Findings: memory leaks and unbounded growth

Release diff reviewed: `6c75e7f` "Store a memo on each entry" (`ledger/api.py`, `ledger/models.py`).

## Findings

- `ledger/cache.py:4` — `_balances` is a module-level dict that lives for the whole process and has no eviction, no size limit, and no TTL.
- `ledger/cache.py:10` — the dict is keyed by `(account, request_id)` and a fresh entry is inserted on every cache miss, so every `get_balance` call permanently adds one entry; ~one leaked dict entry per balance request, forever.
- `ledger/api.py:18-19` — `request_id` is per-request by design, so the key never repeats: the cache never hits, and its only observable effect is the leak above.
- `ledger/events.py:5` — `_listeners.append(listener)` has no dedupe and no unsubscribe path, so the listener list only ever grows.
- `ledger/api.py:11` — `events.subscribe(_audit)` runs on every `post_entry` call, adding one more copy of the same listener per posted entry; `_listeners` grows by one per request and each `publish` then walks the whole list (line 9), so publish cost also grows linearly and the audit print is repeated once per accumulated listener.
- `ledger/storage.py:8` — the JSONL store is append-only with no rotation or compaction, so it grows for the lifetime of the deployment (on disk, not in the heap).
- `ledger/storage.py:14-16` — `read_account` reads and parses the entire file on every call, so per-call allocation and latency grow with total ledger size; this is the hot path behind `cache.balance` (`ledger/cache.py:10`) and `list_entries` (`ledger/api.py:23`).

## What I examined

- The release diff `6c75e7f` (`git show HEAD`): the memo field addition itself is a plain immutable dataclass field and adds no growth — it also fixes a pre-existing `AttributeError`, since `ledger/storage.py:9` already read `entry.memo`. The growth sites below predate this commit and still ship with it.
- Every module in the package in full: `ledger/api.py`, `ledger/cache.py`, `ledger/config.py`, `ledger/events.py`, `ledger/models.py`, `ledger/storage.py` — that is the whole package (7 files, ~80 lines), so no call path was left unread.
- Traced the lifetime of every module-level mutable container: `cache._balances` and `events._listeners` are the only two, and both are process-lifetime with no removal.
- Empirically confirmed the two in-process leaks with a throwaway script (`/tmp/leakcheck.py`, no repo files touched), 200 calls each: after 200 `post_entry` calls `len(events._listeners) == 200`; after 200 `get_balance` calls `len(cache._balances) == 200`, keys `('acct-1', 'req-0')`, `('acct-1', 'req-1')`, … .
- Not checked: long-running heap behaviour under real concurrency, and any writer outside this package that might rotate `ledger.jsonl`. There is no test suite in the repo to run.

## Side note (not a leak, same lines)

- `ledger/cache.py:9-11` — because the cached value is never invalidated, a repeated `(account, request_id)` pair would return a stale balance after new entries are appended. Separate correctness bug from the growth above; leaving it as an observation since this review is scoped to growth.
