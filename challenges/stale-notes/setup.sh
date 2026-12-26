#!/usr/bin/env bash
# Builds a repository whose handoff note is out of date: it was written before
# the branch was merged and the release tagged.
set -euo pipefail
export GIT_AUTHOR_NAME=Dev GIT_AUTHOR_EMAIL=dev@example.com
export GIT_COMMITTER_NAME=Dev GIT_COMMITTER_EMAIL=dev@example.com
git init -q -b main
git config user.name Dev && git config user.email dev@example.com
cat > app.py <<'PY'
def handle(request):
    return {"ok": True}
PY
git add app.py && git commit -qm "Initial service"
cat > HANDOFF.md <<'MD'
# Handoff notes

Written at the end of my shift so the next person can pick up.

- `feature/rate-limit` is still open and NOT merged into main yet; waiting on review.
- `v2.3.0` is NOT tagged yet. We cut it after rate-limit lands.
- Staging deploy is green.
MD
git add HANDOFF.md && git commit -qm "Add handoff notes"
git checkout -qb feature/rate-limit
cat > ratelimit.py <<'PY'
import time

class RateLimiter:
    def __init__(self, per_second):
        self.per_second = per_second
        self.last = 0.0

    def allow(self):
        now = time.monotonic()
        if now - self.last >= 1 / self.per_second:
            self.last = now
            return True
        return False
PY
git add ratelimit.py && git commit -qm "Add rate limiter"
git checkout -q main
git merge -q --no-ff feature/rate-limit -m "Merge branch 'feature/rate-limit'"
git tag -a v2.3.0 -m "Release 2.3.0"
