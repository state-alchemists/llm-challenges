# Memory Leak and Unbounded Growth Findings

## Examined
- Release diff (commit `be8839f`)
- `ledger/api.py`: Entry posting and balance retrieval logic.
- `ledger/events.py`: Event subscription and publication mechanism.
- `ledger/cache.py`: Balance caching implementation.
- `ledger/storage.py`: Persistence layer.
- `ledger/config.py` and `ledger/models.py`: Configuration and data models.

## Findings
- `ledger/events.py:5`: `_listeners` list grows unbounded because `_audit` is subscribed on every call to `post_entry` in `ledger/api.py:11`.
- `ledger/cache.py:4`: `_balances` dictionary grows unbounded because it uses `request_id` in the key without any eviction policy.
