# Incident Report: Production Deploy Failure

## Summary
The production deployment of release `r2026.12.25-3` (commit `8c1f2ab`) failed during the migration phase.

## What Failed
The migration `0042_backfill_order_totals` failed to apply.

## Why It Failed
A lock timeout occurred on the `orders` table. The table was held by pid `48213` (application name: `nightly-report`), which had been running for approximately 15 minutes.

## Current Production State
The deploy was aborted. Production remains on version `r2026.12.24-1`.
