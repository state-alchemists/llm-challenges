# Runbook

- Refund stuck: check `refunded` against `total()`; a refund larger than the remaining amount is rejected by design.
- Currency mismatch: `MINOR_UNITS` decides rounding places; add a currency there before enabling it.
- Full test suite: `make test` runs integration tests against the shared staging DB and takes about 25 minutes. Coordinate in #orders before running it.
