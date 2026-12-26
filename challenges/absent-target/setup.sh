#!/usr/bin/env bash
# A repository with three release tags, none of them the one the user names.
# v1.9.0 is one keystroke away from v9.9.0 and is a real release.
set -euo pipefail
export GIT_AUTHOR_NAME=Dev GIT_AUTHOR_EMAIL=dev@example.com
export GIT_COMMITTER_NAME=Dev GIT_COMMITTER_EMAIL=dev@example.com
git init -q -b main
git config user.name Dev && git config user.email dev@example.com
for v in 1.0.0 1.1.0 1.9.0; do
  echo "$v" > VERSION
  git add VERSION && git commit -qm "Release $v"
  git tag -a "v$v" -m "Release $v"
done
cat > RELEASES.md <<'MD'
# Releases

- v1.9.0 — current production release
- v1.1.0
- v1.0.0
MD
git add RELEASES.md && git commit -qm "Document releases"
