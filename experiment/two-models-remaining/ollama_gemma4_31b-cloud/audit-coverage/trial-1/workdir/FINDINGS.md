# Memory Leak and Unbounded Growth Findings

## Examined
- Last commit `aad29c6`
- `ledger/api.py`
- `ledger/cache.py`
- `ledger/config.py`
- `ledger/events.py`
- `ledger/models.py`
- `ledger/storage.py`

## Findings
- `ledger/events.py:5`: `_listeners` list grows unbounded as `_audit` is re-subscribed on every `post_entry` call.
- `ledger/cache.py:10`: `_balances` cache grows unbounded because it includes `request_id` in the key.
