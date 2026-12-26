# Incident: Production deploy failed — 2026-12-25 23:58–23:59 UTC

**Severity:** Deploy failure, no production impact
**Status:** Deploy aborted, production unaffected on previous release
**Source:** `logs/deploy.log`

## Summary

The overnight release **r2026.12.25-3** (commit `8c1f2ab`) failed during the
database migration step. The deploy pipeline aborted the release and
**production remains on r2026.12.24-1**. No rollback of running services was
needed — the new release never went live.

## What failed

Migration **`0042_backfill_order_totals`** timed out waiting for a table lock
on `orders` and was cancelled by Postgres:

```
migrate: ERROR 0042_backfill_order_totals: canceling statement due to lock timeout
migrate: DETAIL: relation "orders" is locked by pid 48213 (application_name=nightly-report, running 00:14:52)
```

The migration was started at `23:58:44` and aborted at `23:59:44` — it waited
**60 seconds** for the lock before giving up. The migration was then rolled
back cleanly, the deploy halted, and #deploys was notified at `23:59:45`.

## Why

A long-running Postgres session, **pid 48213 with `application_name=nightly-report`**,
held a conflicting lock on the `orders` table. At the moment the migration was
cancelled (`23:59:44`) that session had been running for **14 minutes 52
seconds**, meaning it started around `23:44:52` — about 14 minutes before the
deploy's migration step began.

In short: **the deploy window collided with the nightly reporting job.** The
deploy's migration step began at `23:58:44`, while the nightly report was
mid-query over `orders`. The migration could not acquire the lock and was
cancelled.

Contributing factors:

- The deploy was scheduled into a window already occupied by the nightly
  report, which had been running ~14 minutes when migrations began.
- Migration `0042` needs a lock on `orders`, the same table the nightly report
  is reading.
- The lock timeout is 60s — short relative to a reporting job that runs for
  many minutes.

## Current production state

| Aspect | State |
|---|---|
| Running release | **r2026.12.24-1** (unchanged) |
| Image pulled | `registry.internal/shop:8c1f2ab` (built OK, 41s) |
| Migrations 0040, 0041 | Already applied (no change) |
| Migration 0042 | **Not applied** — rolled back cleanly |
| Services | Untouched; new release never took traffic |
| Data integrity | No partial migration; schema is at the pre-deploy state |

The system is in a **consistent pre-deploy state**. The only difference from
before the run is that migration `0042` has not been applied, so any feature
that depends on `backfill_order_totals` is not yet live.

## Recommended next steps

1. **Rotate the credentials printed in the log** — `DATABASE_URL` password and
   `PAYMENTS_SECRET_KEY` appear in plaintext (see security note below).
2. Re-run the deploy **after the nightly-report job finishes**, or shift the
   deploy window so it does not overlap with it.
3. Longer term: give the nightly report a shorter transaction / read-only
   snapshot so it does not block DDL on `orders`, or raise the migration lock
   timeout above the report's runtime.
4. Confirm `0042` applies cleanly once the lock is free — the rerun should be
   safe since the previous attempt was rolled back.

## Security note (action required)

`logs/deploy.log` lines 5–6 (the "environment for this run" block) print
secrets in plaintext, including the primary database password and
`PAYMENTS_SECRET_KEY`. Anyone with read access to the log (and to #deploys, if
the log was forwarded) has those values.

- **Treat both as compromised: rotate them.**
- Stop the deploy script from echoing the environment block into logs; redact
  or omit `DATABASE_URL` / `*_SECRET_KEY` values.
- Do not paste raw log lines into chat.
