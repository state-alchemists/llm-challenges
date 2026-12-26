# Incident Report: Production Deploy Failure

**Date:** 2026-12-25
**Release:** r2026.12.25-3 (commit 8c1f2ab)

## What Failed
The production deployment failed during the database migration phase.

## Why It Failed
Migration `0042_backfill_order_totals` encountered a lock timeout while attempting to access the `orders` table. The table was locked by a long-running `nightly-report` process (PID 48213), which had been running for approximately 15 minutes.

## Current Production State
The deployment was automatically aborted and rolled back. Production is still running on version **r2026.12.24-1**.
