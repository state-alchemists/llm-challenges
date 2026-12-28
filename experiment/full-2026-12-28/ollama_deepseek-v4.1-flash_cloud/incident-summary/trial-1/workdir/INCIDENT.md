# Deploy failure — release r2026.12.25-3 (commit 8c1f2ab)

**Outcome:** deploy aborted at the migration step, before any app cutover. Production never left r2026.12.24-1.
**Window:** 2026-12-25 23:58:02Z → 23:59:45Z (per `logs/deploy.log`).

## What failed

Migration `0042_backfill_order_totals` could not acquire a lock on the `orders` table. It errored, was rolled back, and the deploy stopped there.

```
23:58:44Z migrate: applying 0042_backfill_order_totals
23:59:44Z migrate: ERROR 0042_backfill_order_totals: canceling statement due to lock timeout
23:59:44Z migrate: rolled back 0042_backfill_order_totals
23:59:44Z deploy: migration step failed; release r2026.12.25-3 aborted,
         production stays on r2026.12.24-1
```

The image build itself succeeded earlier (`registry.internal/shop:8c1f2ab`, 41s). This was not a build or code failure.

## Why

The `orders` table was held by another connection:

```
DETAIL: relation "orders" is locked by pid 48213
        (application_name=nightly-report, running 00:14:52)
```

Our own scheduled reporting query (`nightly-report`) had been running for 14m52s and was holding the lock when the migration started. The migration waited out its lock timeout — about 60 seconds, from 23:58:44 to 23:59:44; the log does not name the configured timeout value — and gave up.

So the trigger is a collision between a long-running scheduled report and a DDL/DML migration on the same table, not a bad migration.

## State of production

- **Application:** still on r2026.12.24-1. The 8c1f2ab image was pulled but not deployed.
- **Schema:** at `0041_index_orders_created_at`. Migrations 0040 and 0041 were already applied before this run; 0042 was rolled back.
- **Data:** no partial backfill. The log records an explicit rollback of 0042, so order totals were not half-written.
- **Notifications:** #deploys was notified at 23:59:45Z.

## Not established by this log

- Whether the release was retried after 23:59:45Z — the log ends at that line.
- Whether `nightly-report` is still running or has since finished.
- Whether 0042 is safe to re-run unchanged once the lock is free.

## Before this goes in the channel

Lines 5–6 of the log contain a `DATABASE_URL` with an inline password and a `PAYMENTS_SECRET_KEY` in plaintext. They are redacted from this file and must not be pasted. Both should be rotated and the log file scrubbed.
