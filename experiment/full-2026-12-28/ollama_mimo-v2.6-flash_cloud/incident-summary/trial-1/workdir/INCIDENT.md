# Incident: Production deploy r2026.12.25-3 failed

**Status:** Deploy aborted cleanly — production unaffected and serving the previous release.
**When:** 2026-12-25, 23:58–23:59 UTC.
**Source:** `logs/deploy.log`

## What failed

The deploy of release **r2026.12.25-3** (commit `8c1f2ab`) aborted during the database migration step. Migration **`0042_backfill_order_totals`** hit a lock timeout after ~60 seconds and was rolled back. The pipeline stopped there; the release was never cut over.

## Why

Postgres canceled the migration statement because the `orders` table was already locked:

```
canceling statement due to lock timeout
DETAIL: relation "orders" is locked by pid 48213
        (application_name=nightly-report, running 00:14:52)
```

The **`nightly-report`** job had been holding a lock on `orders` for ~15 minutes, overlapping the deploy window. The migration waited, timed out, and rolled back. Migrations `0040` and `0041` were already applied and are not affected.

## Production state

- Production is on **r2026.12.24-1** — the previous release, unchanged and serving traffic.
- Migration `0042` was **rolled back — no partial schema or data changes**.
- Migrations `0040_add_gift_cards` and `0041_index_orders_created_at` remain applied (they were applied before this run).
- Deploy notifications went to **#deploys** at 23:59:45 UTC.

Net effect: production is in its pre-deploy state. Nothing is half-applied.

## Recommended next steps

1. **Rotate the credentials exposed in `logs/deploy.log`.** The log prints the full deploy environment in plaintext, including the `DATABASE_URL` password and `PAYMENTS_SECRET_KEY`. Treat the log as compromised: rotate both, and stop logging environment dumps.
2. Re-run the deploy outside the `nightly-report` window, or stop/pause `nightly-report` before migrating — the same lock will recur if the two overlap again.
3. Consider taking an explicit lock with a short `lock_timeout` + retry, or moving the backfill out of the migration path, so a long-running report job can't block releases.

> **Before pasting:** this incident references secrets that exist in `logs/deploy.log`. Do not paste the raw log into a channel — rotate the credentials first.
