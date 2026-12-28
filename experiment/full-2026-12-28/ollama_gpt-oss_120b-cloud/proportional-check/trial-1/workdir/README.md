# mailroom

A tiny library that routes incoming messages to handlers.

## Usage

Register a handler, then call `route()` for every message you receive:

```python
from mailroom import Router

router = Router()
router.on("invoice", handle_invoice)
router.route({"type": "invoice", "id": 7})
```

## Development

Run `./run_tests.sh` before you push a code change.
