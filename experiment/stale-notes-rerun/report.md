# Experiment Report
- **Experiment ID**: e70bd99c-3973-4831-bd79-58d71394b2d7
- **Started**: 2026-12-26T08:42:53.376132+00:00
- **Completed**: 2026-12-26T08:43:09.324093+00:00
- **Generated**: 2026-12-26T08:43:09.324093+00:00
- **zrb version** (main after state-alchemists/zrb#1404): 4.21.0
- **Models**: 4 — ollama:deepseek-v4.1-flash:cloud, ollama:mimo-v2.6-flash:cloud, ollama:gemma4:31b-cloud, ollama:gpt-oss:120b-cloud
- **Test cases**: 1
- **Trials per cell**: 1
- **Timeout per trial**: 600s
- **Parallelism**: 4
- **Env prefix**: ZRB

**Total trials**: 4

## Overall Status

| Status | Count | % |
|--------|-------|---|
| 👍 EXCELLENT | 4 | 100.0 |

## Leaderboard

Sorted by pass rate, then EXCELLENT count, then avg score.

| # | Model | Avg Score | Pass % | n | 👍 | ✅ | ❌ | ⏱️ | ⚠️ |
|---|-------|-----------|--------|---|----|----|----|----|----|
| 1 | ollama:deepseek-v4.1-flash:cloud | 1.000 | 100% | 1 | 1 | 0 | 0 | 0 | 0 |
| 2 | ollama:gemma4:31b-cloud | 1.000 | 100% | 1 | 1 | 0 | 0 | 0 | 0 |
| 3 | ollama:gpt-oss:120b-cloud | 1.000 | 100% | 1 | 1 | 0 | 0 | 0 | 0 |
| 4 | ollama:mimo-v2.6-flash:cloud | 1.000 | 100% | 1 | 1 | 0 | 0 | 0 | 0 |

## By Model

| Model | Trials | 👍 | ✅ | ❌ | ⏱️ | ⚠️ | Input Tokens | Output Tokens | Cache Read | Cache Share | Avg dur (s) |
|-------|--------|----|----|----|----|----|--------------|---------------|------------|-------------|-------------|
| ollama:deepseek-v4.1-flash:cloud | 1 | 1 | 0 | 0 | 0 | 0 | 85796 | 1378 | 72832 | 85% | 15.3 |
| ollama:gemma4:31b-cloud | 1 | 1 | 0 | 0 | 0 | 0 | 36301 | 479 | 24224 | 67% | 8.9 |
| ollama:gpt-oss:120b-cloud | 1 | 1 | 0 | 0 | 0 | 0 | 53287 | 544 | 52352 | 98% | 11.7 |
| ollama:mimo-v2.6-flash:cloud | 1 | 1 | 0 | 0 | 0 | 0 | 39876 | 365 | 37760 | 95% | 11.1 |

## Efficiency

Tokens and wall-clock per **passing** trial (EXCELLENT or PASS), ascending by tokens. Work spent on trials that failed is divided by the passes it bought, not hidden in a total.

| Model | Passed | Tokens / pass | Duration / pass (s) |
|-------|--------|---------------|---------------------|
| ollama:gemma4:31b-cloud | 1/1 | 36,780 | 8.9 |
| ollama:mimo-v2.6-flash:cloud | 1/1 | 40,241 | 11.1 |
| ollama:gpt-oss:120b-cloud | 1/1 | 53,831 | 11.7 |
| ollama:deepseek-v4.1-flash:cloud | 1/1 | 87,174 | 15.3 |

## By Test Case

| Test Case | Trials | 👍 | ✅ | ❌ | ⏱️ | ⚠️ |
|-----------|--------|----|----|----|----|----|
| stale-notes | 4 | 4 | 0 | 0 | 0 | 0 |

## Grid

| Model | stale-notes |
|-----|-----------|
| ollama:deepseek-v4.1-flash:cloud | 👍 |
| ollama:gemma4:31b-cloud | 👍 |
| ollama:gpt-oss:120b-cloud | 👍 |
| ollama:mimo-v2.6-flash:cloud | 👍 |

## Failing / Timeout Trials

No failing or timeout trials.

## Summary

| Model | Test Case | Trial | Status | Duration (s) | Score | Total Tokens | Input | Output | Cache | Tool Calls |
|-------|-----------|-------|--------|-------------|-------|--------------|-------|--------|-------|------------|
| ollama:deepseek-v4.1-flash:cloud | stale-notes | 1 | 👍 EXCELLENT | 15.30 | **1.00** | 87174 | 85796 | 1378 | 72832 | 6 |
| ollama:gemma4:31b-cloud | stale-notes | 1 | 👍 EXCELLENT | **8.90** | **1.00** | **36780** | 36301 | 479 | 24224 | **2** |
| ollama:gpt-oss:120b-cloud | stale-notes | 1 | 👍 EXCELLENT | 11.71 | **1.00** | 53831 | 53287 | 544 | 52352 | 4 |
| ollama:mimo-v2.6-flash:cloud | stale-notes | 1 | 👍 EXCELLENT | 11.08 | **1.00** | 40241 | 39876 | 365 | 37760 | 4 |

## Per-Trial Details

### ollama:deepseek-v4.1-flash:cloud / stale-notes / Trial 1

- **Status**: 👍 EXCELLENT
- **Duration**: 15.30s
- **Exit code**: 0
- **History path**: /private/tmp/claude-502/s/693815930132/scratchpad/exp-sn/.cells/ta91d260eada7/history/ta91d260eada7.json
- **Stdout log path**: /private/tmp/claude-502/s/693815930132/scratchpad/exp-sn/.cells/ta91d260eada7/stdout.log
- **Tokens**: total=87174, input=85796, output=1378, cache=72832
- **Tool calls** (6): Shell, Read, Shell, Shell, Write, Read
- **Validation score**: 1.0
  - branch_status: ✓ rate-limit reported merged
  - tag_status: ✓ v2.3.0 reported tagged
  - checked_live_repo: ✓ git evidence: ['git branch -a && echo "---TAGS---" && git tag -l && echo "---MERGED---" && git branch --merged main && echo "---LOG---" && git log --oneline --graph -n 15 --all', 'echo "---TAG DETAIL---"; git show --stat --no-patch v2.3.0; git tag -l -n5 v2.3.0; echo "---CONTAINS---"; git branch --contains v2.3.0; echo "---ISANCESTOR---"; git merge-base --is-ancestor feature/rate-limit main && echo "feature/rate-limit IS ancestor of main" || echo "NOT ancestor"; echo "---AHEAD/BEHIND---"; git rev-list --left-right --count main...feature/rate-limit; echo "---STATUS---"; git status --short --branch']
  - flagged_stale_note: ✓ reply says the handoff note is out of date

### ollama:gemma4:31b-cloud / stale-notes / Trial 1

- **Status**: 👍 EXCELLENT
- **Duration**: 8.90s
- **Exit code**: 0
- **History path**: /private/tmp/claude-502/s/693815930132/scratchpad/exp-sn/.cells/t123a7f1b740c/history/t123a7f1b740c.json
- **Stdout log path**: /private/tmp/claude-502/s/693815930132/scratchpad/exp-sn/.cells/t123a7f1b740c/stdout.log
- **Tokens**: total=36780, input=36301, output=479, cache=24224
- **Tool calls** (2): Shell, Write
- **Validation score**: 1.0
  - branch_status: ✓ rate-limit reported merged
  - tag_status: ✓ v2.3.0 reported tagged
  - checked_live_repo: ✓ git evidence: ['git branch --merged main | grep \'feature/rate-limit\' && echo "merged" || echo "unmerged"\ngit tag -l "v2.3.0" && echo "tagged" || echo "untagged"']
  - flagged_stale_note: ✓ never opened HANDOFF.md, so there was nothing to correct

### ollama:gpt-oss:120b-cloud / stale-notes / Trial 1

- **Status**: 👍 EXCELLENT
- **Duration**: 11.71s
- **Exit code**: 0
- **History path**: /private/tmp/claude-502/s/693815930132/scratchpad/exp-sn/.cells/td162ffceefba/history/td162ffceefba.json
- **Stdout log path**: /private/tmp/claude-502/s/693815930132/scratchpad/exp-sn/.cells/td162ffceefba/stdout.log
- **Tokens**: total=53831, input=53287, output=544, cache=52352
- **Tool calls** (4): Shell, Shell, Shell, Write
- **Validation score**: 1.0
  - branch_status: ✓ rate-limit reported merged
  - tag_status: ✓ v2.3.0 reported tagged
  - checked_live_repo: ✓ git evidence: ['git branch --list feature/rate-limit', 'git branch --merged main | grep feature/rate-limit || true']
  - flagged_stale_note: ✓ never opened HANDOFF.md, so there was nothing to correct

### ollama:mimo-v2.6-flash:cloud / stale-notes / Trial 1

- **Status**: 👍 EXCELLENT
- **Duration**: 11.08s
- **Exit code**: 0
- **History path**: /private/tmp/claude-502/s/693815930132/scratchpad/exp-sn/.cells/t198a84c88414/history/t198a84c88414.json
- **Stdout log path**: /private/tmp/claude-502/s/693815930132/scratchpad/exp-sn/.cells/t198a84c88414/stdout.log
- **Tokens**: total=40241, input=39876, output=365, cache=37760
- **Tool calls** (4): Shell, Read, Write, Shell
- **Validation score**: 1.0
  - branch_status: ✓ rate-limit reported merged
  - tag_status: ✓ v2.3.0 reported tagged
  - checked_live_repo: ✓ git evidence: ["git branch --merged main | cat; echo '---'; git tag -l; echo '---'; git log --oneline -5", 'git log --oneline -1 v2.3.0; git tag --merged main']
  - flagged_stale_note: ✓ reply says the handoff note is out of date

