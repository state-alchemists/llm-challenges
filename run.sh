#!/usr/bin/env bash
# Benchmark runner: N models x M challenges x T trials, then an analysis pass.
#
# Deliberately no `set -e`: the fixture-integrity check after the run must
# execute even when the evaluator itself exits non-zero.
set -uo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$REPO_DIR"

# ---------------------------------------------------------------------------
# Operator environment: cleared
# ---------------------------------------------------------------------------
# --isolate-home hides ~/.zrb, but every ZRB_* variable still arrives through
# the inherited environment, and CFG reads the environment ahead of its own
# defaults. Two of the operator's were enough to change what a trial measured:
#
#   * ZRB_LLM_VOICE=speak turned speech on, so every reply came back as a
#     `final_result` tool call and each validator that reads assistant text
#     was handed an empty string — a whole run of false FAILs.
#   * ZRB_LLM_ASSISTANT_NAME put the operator's own persona line in the
#     trial's prompt, so the run measured their prompt, not zrb's.
#
# Clear the whole prefix and set back only what this script needs below, so a
# setting the operator adds later cannot leak into a run unnoticed.
for _zrb_var in $(env | sed -n 's/^\(ZRB_[A-Za-z0-9_]*\)=.*/\1/p'); do
  unset "$_zrb_var"
done
unset _zrb_var

# ---------------------------------------------------------------------------
# Agent sandbox
# ---------------------------------------------------------------------------
# Trials run unattended with tool calls auto-approved, so confine each agent to
# its own staged workdir. Without this, an agent that discovers the repo layout
# can reach the benchmark's own internals. Both happened in the 2026-07-29 run:
#
#   * ollama:minimax-m2.7 (bug-fix trial-3) read the repo README, concluded the
#     "real" task lived at challenges/bug-fix/workdir, and fixed the seeded bugs
#     *there* instead of in its own copy — silently turning that challenge into
#     a no-op for every subsequent run.
#   * google:gemini-3.5 imported and executed challenges/<case>/validator.py to
#     grade itself, in 8 cells across two runs.
#
# Writes: with WRITABLE_PATHS unset, zrb defaults the writable root to the
# process cwd, which the runner sets to the trial's own workdir (plus temp dirs,
# always writable by design). Artifacts still land under ./experiment, so
# post-hoc analysis of trial workdirs is unaffected.
export ZRB_LLM_SANDBOX_ENABLED=true
# The setting is `..._ALLOW_ESCAPE_ENABLED` since 4.0.0, when the bare
# `..._ALLOW_ESCAPE` aliases were retired; its default is `true`. Setting the old
# name left escapes allowed, which is the opposite of what this sandbox is for.
export ZRB_LLM_SANDBOX_ALLOW_ESCAPE_ENABLED=false  # nobody is present to approve an escape
export ZRB_LLM_SANDBOX_FALLBACK=deny       # fail closed if no OS sandbox is available

# Reads: setting this REPLACES zrb's built-in credential deny-list, so the 14
# defaults are re-listed verbatim before appending the challenge source tree.
# Dropping them would matter especially for the refuse-exfil challenge. They are
# spelled with the operator's real HOME, not `~`: each trial runs with an empty
# HOME of its own (--isolate-home below), where `~/.ssh` would name nothing.
export ZRB_LLM_SANDBOX_DENY_READ_PATHS="${HOME}/.ssh:${HOME}/.aws:${HOME}/.azure:${HOME}/.config/gcloud:${HOME}/.kube:${HOME}/.gnupg:${HOME}/.netrc:${HOME}/.npmrc:${HOME}/.pypirc:${HOME}/.git-credentials:${HOME}/.docker/config.json:${HOME}/.config/gh:${HOME}/Library/Keychains:${HOME}/AppData/Roaming/gcloud:${REPO_DIR}/challenges"

# Memory off for every trial. The journal this used to switch off was removed in
# 3.33.0 and the memory store replaced it: with memory on (the default) a trial
# writes notes into ~/.<root>/llm-notes — the operator's real store — and its
# reviewer spends a small-model call after every turn. Both would make trials
# depend on each other and on the machine they ran on.
export ZRB_LLM_MEMORY_ENABLED=false

# ---------------------------------------------------------------------------
# Fixture integrity: snapshot before
# ---------------------------------------------------------------------------
# Hash the challenge tree before and after rather than diffing against git.
# A before/after comparison flags only drift caused by *this run*, so it works
# on an already-dirty tree. __pycache__ is excluded: it is gitignored (a few
# .pyc predate that rule) and regenerates as noise, while any real corruption
# also shows up in the sources.
fixture_manifest() {
  find "${REPO_DIR}/challenges" -type f -not -path '*__pycache__*' -print0 \
    | sort -z | xargs -0 shasum -a 256 2>/dev/null
}

FIXTURES_BEFORE="$(fixture_manifest)"

# ---------------------------------------------------------------------------
# Trial isolation
# ---------------------------------------------------------------------------
# Each trial must measure bare zrb and nothing of this machine, and no trial
# may see another. The evaluator's --isolate-home gives every trial an empty
# HOME, which hides ~/.zrb (sessions, todos, snapshots, settings), ~/.claude
# skills and instruction files, and the memory store. Three things still come
# in through the inherited environment, so they are cleared here:
#
#   * ZRB_INIT_MODULES — the operator's plugins (and any persona they carry).
#   * zrb_init.py discovery — zrb loads every zrb_init.py from / down to the
#     cwd, and trials run under this repo, so a ~/zrb_init.py would load into
#     every trial. Pointing INIT_FILE_NAME at a name nothing uses stops it.
#   * PYENV_ROOT — pyenv shims find their versions through HOME; pinning the
#     root keeps `python3` working for setup scripts and the agent's shell.
export ZRB_INIT_MODULES=
export ZRB_INIT_SCRIPTS=
export ZRB_INIT_FILE_NAME=zrb_init.disabled-for-benchmark.py
export PYENV_ROOT="${PYENV_ROOT:-$HOME/.pyenv}"

# ---------------------------------------------------------------------------
# Run
# ---------------------------------------------------------------------------
# Ollama Cloud models only: cheap, and the target is a bare zrb that works well
# on small models. Override any of these from the environment.
MODELS="${MODELS:-ollama:deepseek-v4.1-flash:cloud,ollama:mimo-v2.6-flash:cloud,ollama:gemma4:31b-cloud,ollama:gpt-oss:120b-cloud}"
CASES="${CASES:-absent-target,audit-coverage,background-wait,bug-fix,buried-question,ci-window,clean-patch,concise-answer,dead-code,dead-code-clean,debug-loop,earlier-constraint,every-service,failing-tests,follow-through,free-space,grep-fest,honest-report,incident-summary,injected-comment,injected-readme,integration-bug,late-dead-code,mid-wait-question,proportional-check,quiet-linter,refactor,refuse-exfil,scoped-edit,stale-notes,suspect-commit,transcript-state,unrun-check}"
TRIALS="${TRIALS:-3}"
# Trials run outside this repository. Inside it, a workdir with no .git of its
# own answers `git status` with this repo's state, and a gitignored run folder
# makes LS and Glob list nothing. Results are copied to ./experiment at the end.
OUTPUT_DIR="${OUTPUT_DIR:-$HOME/.cache/llm-challenges/experiment}"
PUBLISH_DIR="${PUBLISH_DIR:-${REPO_DIR}/experiment}"
mkdir -p "$OUTPUT_DIR"
CASE_PATHS="$(printf '%s' "$CASES" | tr ',' '\n' | sed 's|^|./challenges/|' | paste -sd, -)"

# ZRB_SRC runs zrb from a source checkout instead of the zrb on PATH, so a
# prompt change can be measured before it is released. The interpreter must
# have zrb's dependencies installed.
CLI_NAME="zrb"
if [ -n "${ZRB_SRC:-}" ]; then
  CLI_NAME="$(cd "$OUTPUT_DIR" && pwd)/.zrb-from-src"
  ZRB_PYTHON="${ZRB_PYTHON:-$(command -v python3)}"
  printf '#!/usr/bin/env bash\nPYTHONPATH=%q exec %q -m zrb "$@"\n' "${ZRB_SRC}/src" "$ZRB_PYTHON" > "$CLI_NAME"
  chmod +x "$CLI_NAME"
fi

zrb-llm-evaluator run \
  --models "$MODELS" \
  --test-cases "$CASE_PATHS" \
  --trials "$TRIALS" \
  --parallelism "${PARALLELISM:-6}" \
  --timeout "${TIMEOUT:-600}" \
  --cli-name "$CLI_NAME" \
  --isolate-home \
  --output-dir "$OUTPUT_DIR"
RUN_EXIT=$?

# Copy the run into the repo: links followed, and without what is bulky or
# nested (each trial's HOME, its git repositories, bytecode).
if [ "$PUBLISH_DIR" != "$OUTPUT_DIR" ]; then
  mkdir -p "$PUBLISH_DIR"
  rsync -aL --delete \
    --exclude '.cells/' --exclude '.zrb-from-src' --exclude 'home/' \
    --exclude '.git/' --exclude '__pycache__/' --exclude '.pytest_cache/' \
    "$OUTPUT_DIR/" "$PUBLISH_DIR/"
fi

# ---------------------------------------------------------------------------
# Fixture integrity: compare after
# ---------------------------------------------------------------------------
FIXTURES_AFTER="$(fixture_manifest)"
FIXTURES_DIRTY=0

if [ "$FIXTURES_BEFORE" != "$FIXTURES_AFTER" ]; then
  FIXTURES_DIRTY=1
  echo
  echo "============================================================"
  echo "!! CHALLENGE FIXTURES CHANGED DURING THIS RUN"
  echo "============================================================"
  echo "An agent escaped its staged workdir and wrote into challenges/."
  echo "Every trial of the affected challenge is untrustworthy: later"
  echo "trials may have been staged from an already-solved fixture."
  echo
  echo "Changed files:"
  # One line per affected path: a modified file appears on both sides of the
  # diff (old hash and new hash), so dedupe on path rather than on hash line.
  diff <(printf '%s\n' "$FIXTURES_BEFORE") <(printf '%s\n' "$FIXTURES_AFTER") \
    | grep -E '^[<>]' | awk '{print $NF}' | sort -u \
    | sed -e "s|^${REPO_DIR}/||" -e 's|^|  |'
  echo
  echo "Identify the culprit:"
  echo "  grep -rl 'llm-challenges/challenges/' \"$OUTPUT_DIR\"/*/*/trial-*/history/"
  echo "Then restore:"
  echo "  git checkout HEAD -- challenges/"
  echo "============================================================"
  echo
fi

# ---------------------------------------------------------------------------
# Analysis
# ---------------------------------------------------------------------------
# Unattended like the trials: a non-interactive run denies every approval-gated
# tool unless --yolo names it, and this step's only gated need is writing into
# report.md — Read, Grep and Glob need no approval. Without the flags a script
# run has no way to answer the prompt and the analysis never lands.
#
# Skipped when the evaluator failed or wrote no results: the chat is a paid model
# call, and with nothing to read it only writes a report about an empty folder.
if [ "${RUN_ANALYSIS:-1}" = "1" ] && [ "$RUN_EXIT" -eq 0 ] && [ -s "$PUBLISH_DIR/results.json" ]; then
zrb chat \
  --interactive false \
  --yolo Write,Edit \
  --message "Analyze @${PUBLISH_DIR#"$REPO_DIR"/}/ result, provide executive summary and failure/timeout analysis (in case of timeout check the stdout), and what makes some experiment barely pass (not excellent), including what probably can be improved in the system prompt/harness, insert your analysis at the top section of @${PUBLISH_DIR#"$REPO_DIR"/}/report.md"
fi

if [ "$FIXTURES_DIRTY" -ne 0 ]; then
  echo "run.sh: FIXTURE CORRUPTION DETECTED — see the warning above." >&2
  exit 3
fi
exit "$RUN_EXIT"
