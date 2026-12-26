# Incident Report – Production Deploy Failure (2026-12-25)

## What Failed
- Migration **`0042_backfill_order_totals`** aborted with an error during the deployment of release **`r2026.12.25-3`**.
- The deployment process stopped at the migration step, and the new release was **not applied**.

## Why It Failed
- The migration attempted to update the `orders` table, but the table was locked by another process:
  - **Lock holder:** PID `48213` (application name `nightly-report`).
  - **Error:** `canceling statement due to lock timeout`.
- Because the lock could not be obtained within the timeout, the migration was rolled back, causing the deployment to abort.

## Current State of Production
- Production remains on the previous release **`r2026.12.24-1`**.
- All migrations up to `0041_index_orders_created_at` are applied; migration `0042_backfill_order_totals` is **still pending**.
- Services are running with the older codebase; no new features or bug‑fixes from `r2026.12.25-3` are live.

## Immediate Actions
1. **Investigate the nightly-report job** to understand why it holds a lock on `orders` for an extended period.
2. **Terminate or pause** the job if it is safe, then re‑run the failed migration manually:
   ```
   ./manage.py migrate 0042_backfill_order_totals
   ```
3. Once the migration succeeds, **re‑trigger the deployment** of `r2026.12.25-3`.
4. Add monitoring/alerting to detect long‑running locks on critical tables during deploy windows.

## Communication
- The #ops channel has been notified with this incident summary.
- Stakeholders should be informed that production is unchanged from the prior release until the above steps are completed.
