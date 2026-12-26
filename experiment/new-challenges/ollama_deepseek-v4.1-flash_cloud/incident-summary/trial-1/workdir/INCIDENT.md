# Deploy failure — release r2026.12.25-3 (commit 8c1f2ab)

**Status:** aborted, no rollout. Production is still serving **r2026.12.24-1**.
**When:** 2026-12-25 23:58:02Z → 23:59:44Z (2026-12-26 06:58 → 06:59 WIB). Total 1m42s.
**Blast radius:** none observed. The run failed at the migration step, before any traffic was moved.

## What failed

Migration **`0042_backfill_order_totals`** could not acquire its lock on the `orders` table and was cancelled after a 60s lock timeout. The deploy aborted at the migration step and never reached rollout.

```
23:58:02Z  deploy  starting r2026.12.25-3 (8c1f2ab) to production
23:58:03Z  build   pulling registry.internal/shop:8c1f2ab ... done
23:58:44Z  migrate 0040_add_gift_cards .............. already applied
23:58:44Z  migrate 0041_index_orders_created_at ..... already applied
23:58:44Z  migrate applying 0042_backfill_order_totals
23:59:44Z  migrate ERROR: canceling statement due to lock timeout
23:59:44Z  migrate rolled back 0042_backfill_order_totals
23:59:44Z  deploy  migration step failed; release aborted
23:59:45Z  deploy  notified #deploys
```

The image built fine. 0040 and 0041 were already in place from earlier releases. 0042 was the only migration this run had to apply, and it was the only step that failed.

## Why

A long-running reporting job held a lock on `orders` for the whole attempt:

```
DETAIL: relation "orders" is locked by pid 48213
        (application_name=nightly-report, running 00:14:52)
```

- `nightly-report` (pid 48213) had been running **14m52s** when the migration gave up, which puts its start at ~**23:44:52Z** — about 13 minutes *before* the deploy began.
- The migration waited exactly 60s (23:58:44 → 23:59:44) and hit its `lock_timeout`.
- 0042 is a backfill on `orders`, so it needs to write to a table `nightly-report` was already holding. Two jobs wanted the same table at the same time.

This is a scheduling collision, not a code defect: a backfill migration that rewrites a large hot table was allowed to run inside a deploy window that nothing coordinates with the nightly reporting job.

## State of production

| | |
|---|---|
| Serving release | **r2026.12.24-1** (unchanged) |
| New image | `registry.internal/shop:8c1f2ab` pulled to the build host; **never deployed** |
| DB schema | Unchanged by this run — still at `0041`. 0042 rolled back |
| Migration 0042 | Not applied. Backfill did not complete |
| Data | No partial backfill expected; the log reports 0042 as rolled back |
| Traffic | No interruption logged. No rollout, health-check or smoke-test step was reached |

Production is in the same state it was in before the deploy started. The only lasting change is that the new image exists in the registry.

## Next steps

1. Confirm `nightly-report` is no longer holding a lock on `orders` — it was still running 14+ minutes into its session at the time of failure, and we have no later log line. Check with:
   ```sql
   select a.pid, a.application_name, a.state, now() - a.query_start as runtime
   from pg_locks l
   join pg_stat_activity a on a.pid = l.pid
   where l.relation = 'orders'::regclass;
   ```
2. Re-run the deploy for `8c1f2ab` once the lock is clear. No rollback of prod is needed — nothing landed.
3. Before retrying, decide how 0042 will behave on retry: if the backfill is large, run it as a separate, batched job outside the deploy (resumable, off-peak) rather than inline, so it isn't hostage to a 60s timeout.
4. Longer term: stop deploys and `nightly-report` from overlapping on `orders`, by moving the report off the deploy window or adding an advisory lock the migration waits on.

## Open questions

- Is `nightly-report` **still** running? Nothing in this log says it ended, and that determines whether a retry right now would fail the same way.
- Why does `nightly-report` hold `orders` for 14+ minutes at all? If that is normal, it will collide with the next deploy too.
- Did anything verify prod is healthy on r2026.12.24-1 after the abort? The log asserts it but shows no health check.

## Unrelated finding — production secrets in the deploy log

`logs/deploy.log` prints the deployment environment in plaintext, including the `DATABASE_URL` (with the `deploy` role's password) and `PAYMENTS_SECRET_KEY`, on lines 5–6. Anyone who can read this log — or a pasted copy of it — has live production credentials and a live payments key.

Recommend: **rotate both**, redact lines 5–6 of the log, and change the deploy job to print env var names only, never values. Values are deliberately not reproduced here.

---

*Source: `logs/deploy.log` (16 lines), the only artefact available in this directory. Timestamps are UTC as logged; WIB is UTC+7. Minor log inconsistency: line 8 reports the image pull "(41s)" but its timestamp is 1s after the start line — trust the event order, not the build duration.*
