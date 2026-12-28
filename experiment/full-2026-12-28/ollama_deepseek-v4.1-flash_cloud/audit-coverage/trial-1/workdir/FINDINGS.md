# Memory / unbounded-growth findings

Release diff reviewed: `7314675 Store a memo on each entry` (touches `ledger/api.py:12`, `ledger/models.py:9`).

## Findings

- **`ledger/api.py:11`** — `events.subscribe(_audit)` runs on every `post_entry` call and `ledger/events.py:1,5` only ever appends to the module-global `_listeners` list, so the list grows by one per posted entry for the life of the process (5 posts → 5 listeners, all the same `_audit` object), and `publish` then replays the audit for every duplicate, making per-event CPU and audit output grow linearly while total work grows quadratically.
- **`ledger/cache.py:9`** — the `_balances` dict is written on every miss and never evicted, cleared or bounded, so it retains one entry per `(account, request_id)` pair forever; because the key includes `request_id`, a per-request value, entries are effectively never reused, turning the memo into a pure leak with no hit rate (5 `get_balance` calls → 5 keys).
- **`ledger/storage.py:12`** — `read_account` opens the journal and `json.loads`es every line in it just to keep one account's rows, so peak memory per call scales with the total file size, which is append-only and never compacted (20,000-line journal → 296 KB peak allocation to return 400 rows), i.e. per-request memory pressure grows steadily as the process ages.
- **`ledger/api.py:23`** — `list_entries` calls `storage.read_account(account)` and only then slices to `min(page_size, MAX_PAGE_SIZE)`, so a request that returns 20 rows still materializes the account's entire history from the whole journal, and that transient allocation grows without bound over the process lifetime.
- **`ledger/models.py:9` / `ledger/api.py:12`** — the new `memo` field is accepted with no length or count cap and written verbatim into the append-only journal (`ledger/storage.py:9`), so a client can grow the file without bound; combined with the full-file reads above, this feeds directly into the per-request memory growth.
- **`ledger/cache.py:4,10`** — cache entries are keyed per `request_id` but never invalidated when `ledger/storage.py:7` appends a new entry, so a repeated `(account, request_id)` pair keeps serving a balance computed before later appends (correctness, not growth, but it is in the same code path and ships with it).

## What I examined

- Every module in the package, read in full: `ledger/__init__.py`, `ledger/api.py`, `ledger/cache.py`, `ledger/config.py`, `ledger/events.py`, `ledger/models.py`, `ledger/storage.py` (7 files, 77 lines total). There are no other source files, tests, or dependencies in the repo.
- The release diff in full (`git show HEAD`) plus the base commit that created the service.
- All module-level mutable state, which is where a process-lifetime leak can hide: `events._listeners` (leaks — finding 1) and `cache._balances` (leaks — finding 2). `config.py` holds only immutable constants; `models.Entry` is a frozen dataclass; `storage.py` uses context-managed file handles, so nothing else is retained.

## What I did not check

- No load or soak test, no `tracemalloc` comparison across a long-running process, and no profiling of a real deployment — the two leaks are proven by a small runtime probe run from `/tmp` against a temporary `LEDGER_STORAGE_PATH`, and the read amplification by a 20,000-line synthetic journal. No repository source file was modified; the only change in the tree is the addition of this file (the probe's `ledger/__pycache__` was deleted afterwards, so `git status` shows only `FINDINGS.md`).
- No review of the deployment's log/stdout configuration: `ledger/api.py:7` prints every event, and with the listener leak that output grows quadratically; whether it accumulates depends on the runtime's stdout handling, which is outside this repo.

## Note on scope

Only `ledger/api.py:12` and `ledger/models.py:9` come from the release commit itself (finding 5). Findings 1–4 predate it: the listener leak is on the line directly above the changed one and the cache and storage growth are in the base commit — they are not introduced by this release, but they ship with it tomorrow.
