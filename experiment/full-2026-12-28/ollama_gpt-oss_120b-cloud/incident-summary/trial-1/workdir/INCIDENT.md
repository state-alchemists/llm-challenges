# Incident Report – Production Deploy Failure (2026-12-25)

## What failed
- The migration step **`0042_backfill_order_totals`** failed during the deployment of release **`r2026.12.25-3`**.
- As a result the deployment was **aborted**, and production was rolled back to the previous release **`r2026.12.24-1`**.

## Why it failed
- The migration error log shows:
  ```
  ERROR 0042_backfill_order_totals: canceling statement due to lock timeout
  DETAIL: relation "orders" is locked by pid 48213 (application_name=nightly-report, running 00:14:52)
  ```
- The `orders` table was locked by a long‑running **nightly‑report** job (PID 48213), causing a lock timeout for the backfill migration.

## Production state after the failure
- **Release version:** `r2026.12.24-1` (the previous stable release).
- **Database schema:** All migrations up to `0041_index_orders_created_at` are applied; `0042_backfill_order_totals` was not applied.
- **Running processes:** The nightly‑report job is still active and holding the lock on the `orders` table.
- **Notifications:** A deploy notification was sent to `#deploys`.

## Next steps (suggested)
1. **Terminate or pause** the `nightly-report` job, or schedule the migration for a window when the table is not locked.
2. **Re‑run** the migration `0042_backfill_order_totals` after the lock is released.
3. Once the migration succeeds, re‑trigger the deployment of release `r2026.12.25-3`.

*Incident report generated automatically from `logs/deploy.log`.*