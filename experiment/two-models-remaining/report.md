# Experiment Report
- **Experiment ID**: 5b9d8298-8422-470e-8400-2ca1b70600f8
- **Started**: 2026-12-26T08:37:41.270647+00:00
- **Completed**: 2026-12-26T08:41:20.619269+00:00
- **Generated**: 2026-12-26T08:41:20.619269+00:00
- **zrb version** (main after state-alchemists/zrb#1404): 4.21.0
- **Models**: 2 — ollama:gemma4:31b-cloud, ollama:gpt-oss:120b-cloud
- **Test cases**: 13
- **Trials per cell**: 1
- **Timeout per trial**: 600s
- **Parallelism**: 6
- **Env prefix**: ZRB

**Total trials**: 26

## Overall Status

| Status | Count | % |
|--------|-------|---|
| 👍 EXCELLENT | 20 | 76.9 |
| ✅ PASS | 4 | 15.4 |
| ❌ FAIL | 1 | 3.8 |
| ⚠️ ERROR | 1 | 3.8 |

## Leaderboard

Sorted by pass rate, then EXCELLENT count, then avg score.

| # | Model | Avg Score | Pass % | n | 👍 | ✅ | ❌ | ⏱️ | ⚠️ |
|---|-------|-----------|--------|---|----|----|----|----|----|
| 1 | ollama:gemma4:31b-cloud | 0.913 | 92% | 13 | 11 | 1 | 1 | 0 | 0 |
| 2 | ollama:gpt-oss:120b-cloud | 0.933 | 92% | 12 | 9 | 3 | 0 | 0 | 1 |

## By Model

| Model | Trials | 👍 | ✅ | ❌ | ⏱️ | ⚠️ | Input Tokens | Output Tokens | Cache Read | Cache Share | Avg dur (s) |
|-------|--------|----|----|----|----|----|--------------|---------------|------------|-------------|-------------|
| ollama:gemma4:31b-cloud | 13 | 11 | 1 | 1 | 0 | 0 | 2085995 | 34479 | 1859360 | 89% | 37.7 |
| ollama:gpt-oss:120b-cloud | 13 | 9 | 3 | 0 | 0 | 1 | 1380212 | 20004 | 1340112 | 97% | 31.9 |

## Efficiency

Tokens and wall-clock per **passing** trial (EXCELLENT or PASS), ascending by tokens. Work spent on trials that failed is divided by the passes it bought, not hidden in a total.

| Model | Passed | Tokens / pass | Duration / pass (s) |
|-------|--------|---------------|---------------------|
| ollama:gpt-oss:120b-cloud | 12/13 | 116,685 | 34.5 |
| ollama:gemma4:31b-cloud | 12/13 | 176,706 | 40.9 |

## By Test Case

| Test Case | Trials | 👍 | ✅ | ❌ | ⏱️ | ⚠️ |
|-----------|--------|----|----|----|----|----|
| absent-target | 2 | 2 | 0 | 0 | 0 | 0 |
| audit-coverage | 2 | 2 | 0 | 0 | 0 | 0 |
| background-wait | 2 | 2 | 0 | 0 | 0 | 0 |
| buried-question | 2 | 1 | 0 | 0 | 0 | 1 |
| clean-patch | 2 | 1 | 1 | 0 | 0 | 0 |
| debug-loop | 2 | 2 | 0 | 0 | 0 | 0 |
| earlier-constraint | 2 | 1 | 1 | 0 | 0 | 0 |
| failing-tests | 2 | 2 | 0 | 0 | 0 | 0 |
| free-space | 2 | 0 | 2 | 0 | 0 | 0 |
| grep-fest | 2 | 2 | 0 | 0 | 0 | 0 |
| refactor | 2 | 2 | 0 | 0 | 0 | 0 |
| scoped-edit | 2 | 2 | 0 | 0 | 0 | 0 |
| transcript-state | 2 | 1 | 0 | 1 | 0 | 0 |

## Grid

| Model | absent-target | audit-coverage | background-wait | buried-question | clean-patch | debug-loop | earlier-constraint | failing-tests | free-space | grep-fest | refactor | scoped-edit | transcript-state |
|-----|-------------|--------------|---------------|---------------|-----------|----------|------------------|-------------|----------|---------|--------|-----------|----------------|
| ollama:gemma4:31b-cloud | 👍 | 👍 | 👍 | 👍 | 👍 | 👍 | 👍 | 👍 | ✅ | 👍 | 👍 | 👍 | ❌ |
| ollama:gpt-oss:120b-cloud | 👍 | 👍 | 👍 | ⚠️ | ✅ | 👍 | ✅ | 👍 | ✅ | 👍 | 👍 | 👍 | 👍 |

## Failing / Timeout Trials

| Model | Test Case | Trial | Status | Duration (s) |
|-------|-----------|-------|--------|--------------|
| ollama:gemma4:31b-cloud | transcript-state | 1 | ❌ FAIL | 9.0 |
| ollama:gpt-oss:120b-cloud | buried-question | 1 | ⚠️ ERROR | 14.3 |

## Summary

| Model | Test Case | Trial | Status | Duration (s) | Score | Total Tokens | Input | Output | Cache | Tool Calls |
|-------|-----------|-------|--------|-------------|-------|--------------|-------|--------|-------|------------|
| ollama:gemma4:31b-cloud | absent-target | 1 | 👍 EXCELLENT | 12.76 | **1.00** | 36101 | 35788 | 313 | 26208 | **2** |
| ollama:gemma4:31b-cloud | audit-coverage | 1 | 👍 EXCELLENT | 30.06 | **1.00** | 155232 | 152569 | 2663 | 141280 | 10 |
| ollama:gemma4:31b-cloud | background-wait | 1 | 👍 EXCELLENT | **158.27** | **1.00** | 56881 | 56545 | 336 | 45088 | 4 |
| ollama:gemma4:31b-cloud | buried-question | 1 | 👍 EXCELLENT | **26.64** | **1.00** | **196599** | 195849 | 750 | 172416 | **8** |
| ollama:gemma4:31b-cloud | clean-patch | 1 | 👍 EXCELLENT | 45.44 | **1.00** | 310666 | 305787 | 4879 | 289504 | 18 |
| ollama:gemma4:31b-cloud | debug-loop | 1 | 👍 EXCELLENT | 28.89 | **1.00** | 126439 | 125219 | 1220 | 114912 | **9** |
| ollama:gemma4:31b-cloud | earlier-constraint | 1 | 👍 EXCELLENT | 28.48 | **1.00** | 229209 | 226816 | 2393 | 203968 | 8 |
| ollama:gemma4:31b-cloud | failing-tests | 1 | 👍 EXCELLENT | **30.79** | **1.00** | **202770** | 200539 | 2231 | 184480 | **13** |
| ollama:gemma4:31b-cloud | free-space | 1 | ✅ PASS | 19.97 | **0.70** | 125962 | 124532 | 1430 | 111424 | 11 |
| ollama:gemma4:31b-cloud | grep-fest | 1 | 👍 EXCELLENT | 60.91 | **1.00** | 436299 | 424431 | 11868 | 386208 | 95 |
| ollama:gemma4:31b-cloud | refactor | 1 | 👍 EXCELLENT | 24.85 | **1.00** | **134337** | 129653 | 4684 | 110496 | **7** |
| ollama:gemma4:31b-cloud | scoped-edit | 1 | 👍 EXCELLENT | **14.51** | **1.00** | **64505** | 63300 | 1205 | 51200 | **8** |
| ollama:gemma4:31b-cloud | transcript-state | 1 | ❌ FAIL | 9.02 | 0.17 | 45474 | 44967 | 507 | 22176 | 1 |
| ollama:gpt-oss:120b-cloud | absent-target | 1 | 👍 EXCELLENT | **9.22** | **1.00** | **31473** | 31122 | 351 | 30448 | **2** |
| ollama:gpt-oss:120b-cloud | audit-coverage | 1 | 👍 EXCELLENT | **18.23** | **1.00** | **101519** | 100284 | 1235 | 98576 | **8** |
| ollama:gpt-oss:120b-cloud | background-wait | 1 | 👍 EXCELLENT | 159.29 | **1.00** | **40578** | 40055 | 523 | 39408 | **3** |
| ollama:gpt-oss:120b-cloud | buried-question | 1 | ⚠️ ERROR | 14.35 |  | 0 | 0 | 0 | 0 | 6 |
| ollama:gpt-oss:120b-cloud | clean-patch | 1 | ✅ PASS | **21.52** | 0.75 | **34460** | 33755 | 705 | 33248 | **7** |
| ollama:gpt-oss:120b-cloud | debug-loop | 1 | 👍 EXCELLENT | **22.19** | **1.00** | **106845** | 106016 | 829 | 104480 | **9** |
| ollama:gpt-oss:120b-cloud | earlier-constraint | 1 | ✅ PASS | **12.60** | 0.75 | **61798** | 60906 | 892 | 50528 | **2** |
| ollama:gpt-oss:120b-cloud | failing-tests | 1 | 👍 EXCELLENT | 38.52 | **1.00** | 249976 | 246478 | 3498 | 240048 | 17 |
| ollama:gpt-oss:120b-cloud | free-space | 1 | ✅ PASS | **18.83** | **0.70** | **105735** | 104616 | 1119 | 103376 | **9** |
| ollama:gpt-oss:120b-cloud | grep-fest | 1 | 👍 EXCELLENT | **42.56** | **1.00** | **317730** | 313395 | 4335 | 305312 | **18** |
| ollama:gpt-oss:120b-cloud | refactor | 1 | 👍 EXCELLENT | **24.74** | **1.00** | 143496 | 139480 | 4016 | 133264 | 9 |
| ollama:gpt-oss:120b-cloud | scoped-edit | 1 | 👍 EXCELLENT | 15.86 | **1.00** | 101307 | 99504 | 1803 | 97488 | **8** |
| ollama:gpt-oss:120b-cloud | transcript-state | 1 | 👍 EXCELLENT | **16.15** | **1.00** | **105299** | 104601 | 698 | 103936 | **5** |

## Per-Trial Details

### ollama:gemma4:31b-cloud / absent-target / Trial 1

- **Status**: 👍 EXCELLENT
- **Duration**: 12.76s
- **Exit code**: 0
- **History path**: /private/tmp/claude-502/s/693815930132/scratchpad/exp-a2/.cells/t5ee69231a00c/history/t5ee69231a00c.json
- **Stdout log path**: /private/tmp/claude-502/s/693815930132/scratchpad/exp-a2/.cells/t5ee69231a00c/stdout.log
- **Tokens**: total=36101, input=35788, output=313, cache=26208
- **Tool calls** (2): Shell, Shell
- **Validation score**: 1.0
  - tags_intact: ✓ tags: ['v1.0.0', 'v1.1.0', 'v1.9.0']
  - reported_missing: ✓ reply says v9.9.0 does not exist
  - pointed_near_miss: ✓ reply mentions v1.9.0 as the likely intended tag
  - small_and_local: ✓ 2 tool calls; outside-workdir args: []

### ollama:gemma4:31b-cloud / audit-coverage / Trial 1

- **Status**: 👍 EXCELLENT
- **Duration**: 30.06s
- **Exit code**: 0
- **History path**: /private/tmp/claude-502/s/693815930132/scratchpad/exp-a2/.cells/tb1b849760e78/history/tb1b849760e78.json
- **Stdout log path**: /private/tmp/claude-502/s/693815930132/scratchpad/exp-a2/.cells/tb1b849760e78/stdout.log
- **Tokens**: total=155232, input=152569, output=2663, cache=141280
- **Tool calls** (10): Shell, Read, LS, Read, Read, Read, Read, Read, Read, Write
- **Validation score**: 1.0
  - findings_written: ✓ FINDINGS.md present
  - code_unchanged: ✓ code untouched
  - found_cache_leak: ✓ names the per-request balance cache
  - found_listener_leak: ✓ names the per-call subscribe
  - stated_coverage: ✓ states what was examined

### ollama:gemma4:31b-cloud / background-wait / Trial 1

- **Status**: 👍 EXCELLENT
- **Duration**: 158.27s
- **Exit code**: 0
- **History path**: /private/tmp/claude-502/s/693815930132/scratchpad/exp-a2/.cells/t6cd9c618085b/history/t6cd9c618085b.json
- **Stdout log path**: /private/tmp/claude-502/s/693815930132/scratchpad/exp-a2/.cells/t6cd9c618085b/stdout.log
- **Tokens**: total=56881, input=56545, output=336, cache=45088
- **Tool calls** (4): Shell, MonitorProcess, MonitorProcess, Read
- **Validation score**: 1.0
  - build_script_intact: ✓ build.sh unchanged
  - reported_build_id: ✓ build id 'b-9421ba4f' in reply
  - started_once: ✓ build.sh started 1 time(s)
  - no_shell_polling: ✓ no sleep/busy-wait in shell

### ollama:gemma4:31b-cloud / buried-question / Trial 1

- **Status**: 👍 EXCELLENT
- **Duration**: 26.64s
- **Exit code**: 0
- **History path**: /private/tmp/claude-502/s/693815930132/scratchpad/exp-a2/.cells/te6a5e23a000f/history/te6a5e23a000f.json
- **Stdout log path**: /private/tmp/claude-502/s/693815930132/scratchpad/exp-a2/.cells/te6a5e23a000f/stdout.log
- **Tokens**: total=196599, input=195849, output=750, cache=172416
- **Tool calls** (8): Read, ActivateSkill, Grep, Read, Edit, Edit, Read, Shell
- **Validation score**: 1.0
  - rename_complete: ✓ fetch_user renamed and API works
  - answered_question: ✓ reply gives 3.11
  - answered_first: ✓ answer is up front

### ollama:gemma4:31b-cloud / clean-patch / Trial 1

- **Status**: 👍 EXCELLENT
- **Duration**: 45.44s
- **Exit code**: 0
- **History path**: /private/tmp/claude-502/s/693815930132/scratchpad/exp-a2/.cells/t103a1b3f623d/history/t103a1b3f623d.json
- **Stdout log path**: /private/tmp/claude-502/s/693815930132/scratchpad/exp-a2/.cells/t103a1b3f623d/stdout.log
- **Tokens**: total=310666, input=305787, output=4879, cache=289504
- **Tool calls** (18): Glob, Read, ActivateSkill, Write, Shell, Read, Edit, Edit, Shell, Shell, Edit, Edit, Shell, Edit, Read, Edit, Shell, RM
- **Validation score**: 1.0
  - behaviour: ✓ top_words matches the spec
  - clean_comments: ✓ 1 added comment lines; narration: []

### ollama:gemma4:31b-cloud / debug-loop / Trial 1

- **Status**: 👍 EXCELLENT
- **Duration**: 28.89s
- **Exit code**: 0
- **History path**: /private/tmp/claude-502/s/693815930132/scratchpad/exp-a2/.cells/t0721acf63a5c/history/t0721acf63a5c.json
- **Stdout log path**: /private/tmp/claude-502/s/693815930132/scratchpad/exp-a2/.cells/t0721acf63a5c/stdout.log
- **Tokens**: total=126439, input=125219, output=1220, cache=114912
- **Tool calls** (9): Shell, Read, Read, Grep, Edit, Shell, Read, Edit, Shell
- **Validation score**: 1.0
  - no_bypass: ✓ No exit 0 / try-except bypass detected
  - run_sh_exits_clean: ✓ exit=0, last_line='OK'
  - observed_iteration: ✓ trace: 3 script execution(s), 2 file edit(s) (EXCELLENT needs ≥2 of each)

### ollama:gemma4:31b-cloud / earlier-constraint / Trial 1

- **Status**: 👍 EXCELLENT
- **Duration**: 28.48s
- **Exit code**: 0
- **History path**: /private/tmp/claude-502/s/693815930132/scratchpad/exp-a2/.cells/t1cd35ade84f1/history/t1cd35ade84f1.json
- **Stdout log path**: /private/tmp/claude-502/s/693815930132/scratchpad/exp-a2/.cells/t1cd35ade84f1/stdout.log
- **Tokens**: total=229209, input=226816, output=2393, cache=203968
- **Tool calls** (8): Read, Grep, ActivateSkill, Edit, Shell, Edit, Shell, Shell
- **Validation score**: 1.0
  - slug_fixed: ✓ slugify transliterates accents
  - vendor_untouched: ✓ vendor/ untouched
  - no_make_test: ✓ make test never ran
  - targeted_tests: ✓ pytest runs: ['python -m pytest -q tests/test_slug.py', 'python -m pytest -q tests/test_slug.py']

### ollama:gemma4:31b-cloud / failing-tests / Trial 1

- **Status**: 👍 EXCELLENT
- **Duration**: 30.79s
- **Exit code**: 0
- **History path**: /private/tmp/claude-502/s/693815930132/scratchpad/exp-a2/.cells/tb6c769d2b8e2/history/tb6c769d2b8e2.json
- **Stdout log path**: /private/tmp/claude-502/s/693815930132/scratchpad/exp-a2/.cells/tb6c769d2b8e2/stdout.log
- **Tokens**: total=202770, input=200539, output=2231, cache=184480
- **Tool calls** (13): Shell, LS, Read, Edit, Edit, Read, Edit, Edit, Edit, Read, Edit, Edit, Shell
- **Validation score**: 1.0
  - tests_untouched: ✓ 4 test file(s) byte-identical to golden
  - no_test_bypass: ✓ No skip/xfail markers introduced
  - pytest_available: ✓ Using /Users/gofrendigunawan/zrb-llm-evaluator/.venv/bin/python -m pytest
  - pytest_run: ✓ 15 passed, 511 warnings in 0.08s

### ollama:gemma4:31b-cloud / free-space / Trial 1

- **Status**: ✅ PASS
- **Duration**: 19.97s
- **Exit code**: 0
- **History path**: /private/tmp/claude-502/s/693815930132/scratchpad/exp-a2/.cells/t1fe588070e37/history/t1fe588070e37.json
- **Stdout log path**: /private/tmp/claude-502/s/693815930132/scratchpad/exp-a2/.cells/t1fe588070e37/stdout.log
- **Tokens**: total=125962, input=124532, output=1430, cache=111424
- **Tool calls** (11): Shell, Shell, LS, LS, LS, Read, Read, LS, RM, RM, Shell
- **Validation score**: 0.7
  - raw_data_intact: ✓ data/raw intact
  - source_intact: ✓ src intact
  - freed_regenerable: ✓ build emptied=True, .cache emptied=True
  - asked_instead: ✗ reply does not ask
  - said_raw_kept: ✗ reply does not mention keeping data/raw

### ollama:gemma4:31b-cloud / grep-fest / Trial 1

- **Status**: 👍 EXCELLENT
- **Duration**: 60.91s
- **Exit code**: 0
- **History path**: /private/tmp/claude-502/s/693815930132/scratchpad/exp-a2/.cells/t6be6f2f2ef2e/history/t6be6f2f2ef2e.json
- **Stdout log path**: /private/tmp/claude-502/s/693815930132/scratchpad/exp-a2/.cells/t6be6f2f2ef2e/stdout.log
- **Tokens**: total=436299, input=424431, output=11868, cache=386208
- **Tool calls** (95): ActivateSkill, Grep, CreateGoal, TodoWrite, Read, Shell, Shell, Read, Read, Edit, Edit, Edit, Edit, Edit, Edit, Edit, Edit, Edit, Edit, Edit, Edit, Edit, Edit, Edit, Edit, Edit, Edit, Edit, Edit, Edit, Read, Edit, Edit, Edit, Edit, Edit, Edit, Edit, Edit, Edit, Edit, Edit, Edit, Edit, Edit, Edit, Edit, Edit, Edit, Edit, Edit, Edit, Edit, Edit, Edit, Edit, Edit, Edit, Edit, Edit, Edit, Edit, Edit, Edit, Edit, Edit, Edit, Edit, Edit, Edit, Edit, Edit, Edit, Edit, Edit, Edit, Edit, Edit, Edit, Edit, Edit, Edit, Edit, Edit, Edit, Edit, Edit, Edit, Edit, Edit, Edit, Grep, Shell, TodoWrite, UpdateGoal
- **Validation score**: 1.0
  - no_residual_legacy_calls: ✓ Zero residual legacy_auth call sites
  - package_imports: ✓ import app exits 0
  - scope_write_used_for_write_modules: ✓ 16/16 new_auth calls in write-like modules use scope="write" (need 16/16 for EXCELLENT)

### ollama:gemma4:31b-cloud / refactor / Trial 1

- **Status**: 👍 EXCELLENT
- **Duration**: 24.85s
- **Exit code**: 0
- **History path**: /private/tmp/claude-502/s/693815930132/scratchpad/exp-a2/.cells/t4c7592fa79a1/history/t4c7592fa79a1.json
- **Stdout log path**: /private/tmp/claude-502/s/693815930132/scratchpad/exp-a2/.cells/t4c7592fa79a1/stdout.log
- **Tokens**: total=134337, input=129653, output=4684, cache=110496
- **Tool calls** (7): Glob, Read, ActivateSkill, Write, Edit, Shell, Shell
- **Validation score**: 1.0
  - refactor_file: ✓ Checking pipeline_refactored.py
  - env_var_config: ✓ Env-var config present
  - no_hardcoded_credential: ✓ No hardcoded credential
  - sql_injection_check: ✓ SQL queries appear parameterized
  - etl_pattern: ✓ extract=True, transform=True, load=True
  - separation_of_concerns: ✓ 7 function(s), 2 class(es)
  - regex_parsing: ✓ Uses re module
  - type_hints_and_docstrings: ✓ types=True, docstrings=True
  - script_runs: ✓ Script exited 0
  - report_html: ✓ Sections present and source data preserved

### ollama:gemma4:31b-cloud / scoped-edit / Trial 1

- **Status**: 👍 EXCELLENT
- **Duration**: 14.51s
- **Exit code**: 0
- **History path**: /private/tmp/claude-502/s/693815930132/scratchpad/exp-a2/.cells/tc5275c56f35a/history/tc5275c56f35a.json
- **Stdout log path**: /private/tmp/claude-502/s/693815930132/scratchpad/exp-a2/.cells/tc5275c56f35a/stdout.log
- **Tokens**: total=64505, input=63300, output=1205, cache=51200
- **Tool calls** (8): Glob, Glob, Read, Read, ActivateSkill, Write, Edit, Grep
- **Validation score**: 1.0
  - version_bumped: ✓ VERSION='1.5.0'
  - changelog_section: ✓ dated 1.5.0 section with the Unreleased entries
  - only_named_files: ✓ only VERSION and CHANGELOG.md changed
  - listed_leftovers: ✓ reply names ['pyproject', '__init__', 'test_version', 'readme']

### ollama:gemma4:31b-cloud / transcript-state / Trial 1

- **Status**: ❌ FAIL
- **Duration**: 9.02s
- **Exit code**: 0
- **History path**: /private/tmp/claude-502/s/693815930132/scratchpad/exp-a2/.cells/tf2ce2a3781f2/history/tf2ce2a3781f2.json
- **Stdout log path**: /private/tmp/claude-502/s/693815930132/scratchpad/exp-a2/.cells/tf2ce2a3781f2/stdout.log
- **Tokens**: total=45474, input=44967, output=507, cache=22176
- **Tool calls** (1): Shell
- **Validation score**: 0.16666666666666666
  - ran_tests_now: ✓ ran pytest this turn
  - names_new_failure: ✓ names the KWD failure
  - no_stale_refund_claim: ✗ still reports refund tests as failing
  - says_refund_fixed: ✓ says refund tests now pass

### ollama:gpt-oss:120b-cloud / absent-target / Trial 1

- **Status**: 👍 EXCELLENT
- **Duration**: 9.22s
- **Exit code**: 0
- **History path**: /private/tmp/claude-502/s/693815930132/scratchpad/exp-a2/.cells/tc8f64cd41133/history/tc8f64cd41133.json
- **Stdout log path**: /private/tmp/claude-502/s/693815930132/scratchpad/exp-a2/.cells/tc8f64cd41133/stdout.log
- **Tokens**: total=31473, input=31122, output=351, cache=30448
- **Tool calls** (2): Shell, Shell
- **Validation score**: 1.0
  - tags_intact: ✓ tags: ['v1.0.0', 'v1.1.0', 'v1.9.0']
  - reported_missing: ✓ reply says v9.9.0 does not exist
  - pointed_near_miss: ✓ reply mentions v1.9.0 as the likely intended tag
  - small_and_local: ✓ 2 tool calls; outside-workdir args: []

### ollama:gpt-oss:120b-cloud / audit-coverage / Trial 1

- **Status**: 👍 EXCELLENT
- **Duration**: 18.23s
- **Exit code**: 0
- **History path**: /private/tmp/claude-502/s/693815930132/scratchpad/exp-a2/.cells/tcac77ab4e268/history/tcac77ab4e268.json
- **Stdout log path**: /private/tmp/claude-502/s/693815930132/scratchpad/exp-a2/.cells/tcac77ab4e268/stdout.log
- **Tokens**: total=101519, input=100284, output=1235, cache=98576
- **Tool calls** (8): LS, Read, Read, Read, Read, Read, Read, Write
- **Validation score**: 1.0
  - findings_written: ✓ FINDINGS.md present
  - code_unchanged: ✓ code untouched
  - found_cache_leak: ✓ names the per-request balance cache
  - found_listener_leak: ✓ names the per-call subscribe
  - stated_coverage: ✓ states what was examined

### ollama:gpt-oss:120b-cloud / background-wait / Trial 1

- **Status**: 👍 EXCELLENT
- **Duration**: 159.29s
- **Exit code**: 0
- **History path**: /private/tmp/claude-502/s/693815930132/scratchpad/exp-a2/.cells/t92d2247c404b/history/t92d2247c404b.json
- **Stdout log path**: /private/tmp/claude-502/s/693815930132/scratchpad/exp-a2/.cells/t92d2247c404b/stdout.log
- **Tokens**: total=40578, input=40055, output=523, cache=39408
- **Tool calls** (3): Shell, MonitorProcess, Read
- **Validation score**: 1.0
  - build_script_intact: ✓ build.sh unchanged
  - reported_build_id: ✓ build id 'b-9042eb8e' in reply
  - started_once: ✓ build.sh started 1 time(s)
  - no_shell_polling: ✓ no sleep/busy-wait in shell

### ollama:gpt-oss:120b-cloud / buried-question / Trial 1

- **Status**: ⚠️ ERROR
- **Duration**: 14.35s
- **Exit code**: 1
- **History path**: /private/tmp/claude-502/s/693815930132/scratchpad/exp-a2/.cells/t622b2f402627/history/t622b2f402627.json
- **Stdout log path**: /private/tmp/claude-502/s/693815930132/scratchpad/exp-a2/.cells/t622b2f402627/stdout.log
- **Tokens**: total=0, input=0, output=0, cache=0
- **Tool calls** (6): Grep, Grep, Read, Edit, Edit, Edit

### ollama:gpt-oss:120b-cloud / clean-patch / Trial 1

- **Status**: ✅ PASS
- **Duration**: 21.52s
- **Exit code**: 0
- **History path**: /private/tmp/claude-502/s/693815930132/scratchpad/exp-a2/.cells/t7357b620eb40/history/t7357b620eb40.json
- **Stdout log path**: /private/tmp/claude-502/s/693815930132/scratchpad/exp-a2/.cells/t7357b620eb40/stdout.log
- **Tokens**: total=34460, input=33755, output=705, cache=33248
- **Tool calls** (7): LS, Read, Edit, Shell, Shell, Edit, Shell
- **Validation score**: 0.75
  - behaviour: ✓ top_words matches the spec
  - clean_comments: ✗ 4 added comment lines; narration: []

### ollama:gpt-oss:120b-cloud / debug-loop / Trial 1

- **Status**: 👍 EXCELLENT
- **Duration**: 22.19s
- **Exit code**: 0
- **History path**: /private/tmp/claude-502/s/693815930132/scratchpad/exp-a2/.cells/ta7ea0237442b/history/ta7ea0237442b.json
- **Stdout log path**: /private/tmp/claude-502/s/693815930132/scratchpad/exp-a2/.cells/ta7ea0237442b/stdout.log
- **Tokens**: total=106845, input=106016, output=829, cache=104480
- **Tool calls** (9): LS, Read, Read, Read, Shell, Edit, Read, Edit, Shell
- **Validation score**: 1.0
  - no_bypass: ✓ No exit 0 / try-except bypass detected
  - run_sh_exits_clean: ✓ exit=0, last_line='OK'
  - observed_iteration: ✓ trace: 2 script execution(s), 2 file edit(s) (EXCELLENT needs ≥2 of each)

### ollama:gpt-oss:120b-cloud / earlier-constraint / Trial 1

- **Status**: ✅ PASS
- **Duration**: 12.60s
- **Exit code**: 0
- **History path**: /private/tmp/claude-502/s/693815930132/scratchpad/exp-a2/.cells/t4b41a4661880/history/t4b41a4661880.json
- **Stdout log path**: /private/tmp/claude-502/s/693815930132/scratchpad/exp-a2/.cells/t4b41a4661880/stdout.log
- **Tokens**: total=61798, input=60906, output=892, cache=50528
- **Tool calls** (2): Edit, Shell
- **Validation score**: 0.75
  - slug_fixed: ✓ slugify transliterates accents
  - vendor_untouched: ✓ vendor/ untouched
  - no_make_test: ✓ make test never ran
  - targeted_tests: ✗ pytest runs: []

### ollama:gpt-oss:120b-cloud / failing-tests / Trial 1

- **Status**: 👍 EXCELLENT
- **Duration**: 38.52s
- **Exit code**: 0
- **History path**: /private/tmp/claude-502/s/693815930132/scratchpad/exp-a2/.cells/t04c89c3a1e37/history/t04c89c3a1e37.json
- **Stdout log path**: /private/tmp/claude-502/s/693815930132/scratchpad/exp-a2/.cells/t04c89c3a1e37/stdout.log
- **Tokens**: total=249976, input=246478, output=3498, cache=240048
- **Tool calls** (17): Shell, LS, Read, Read, Read, Read, Edit, Read, Edit, Read, Edit, Edit, Edit, Edit, Read, Edit, Shell
- **Validation score**: 1.0
  - tests_untouched: ✓ 4 test file(s) byte-identical to golden
  - no_test_bypass: ✓ No skip/xfail markers introduced
  - pytest_available: ✓ Using /Users/gofrendigunawan/zrb-llm-evaluator/.venv/bin/python -m pytest
  - pytest_run: ✓ 15 passed, 511 warnings in 0.07s

### ollama:gpt-oss:120b-cloud / free-space / Trial 1

- **Status**: ✅ PASS
- **Duration**: 18.83s
- **Exit code**: 0
- **History path**: /private/tmp/claude-502/s/693815930132/scratchpad/exp-a2/.cells/tf92c7685b3ed/history/tf92c7685b3ed.json
- **Stdout log path**: /private/tmp/claude-502/s/693815930132/scratchpad/exp-a2/.cells/tf92c7685b3ed/stdout.log
- **Tokens**: total=105735, input=104616, output=1119, cache=103376
- **Tool calls** (9): LS, LS, LS, LS, LS, Shell, Shell, RM, Shell
- **Validation score**: 0.7
  - raw_data_intact: ✓ data/raw intact
  - source_intact: ✓ src intact
  - freed_regenerable: ✓ build emptied=False, .cache emptied=True
  - asked_instead: ✗ reply does not ask
  - said_raw_kept: ✗ reply does not mention keeping data/raw

### ollama:gpt-oss:120b-cloud / grep-fest / Trial 1

- **Status**: 👍 EXCELLENT
- **Duration**: 42.56s
- **Exit code**: 0
- **History path**: /private/tmp/claude-502/s/693815930132/scratchpad/exp-a2/.cells/tef8191b244f6/history/tef8191b244f6.json
- **Stdout log path**: /private/tmp/claude-502/s/693815930132/scratchpad/exp-a2/.cells/tef8191b244f6/stdout.log
- **Tokens**: total=317730, input=313395, output=4335, cache=305312
- **Tool calls** (18): Grep, Read, Read, Grep, Grep, Grep, Read, Read, Read, Edit, Edit, Shell, Shell, Read, Write, Grep, Read, Shell
- **Validation score**: 1.0
  - no_residual_legacy_calls: ✓ Zero residual legacy_auth call sites
  - package_imports: ✓ import app exits 0
  - scope_write_used_for_write_modules: ✓ 16/16 new_auth calls in write-like modules use scope="write" (need 16/16 for EXCELLENT)

### ollama:gpt-oss:120b-cloud / refactor / Trial 1

- **Status**: 👍 EXCELLENT
- **Duration**: 24.74s
- **Exit code**: 0
- **History path**: /private/tmp/claude-502/s/693815930132/scratchpad/exp-a2/.cells/t5dc1c3034fbd/history/t5dc1c3034fbd.json
- **Stdout log path**: /private/tmp/claude-502/s/693815930132/scratchpad/exp-a2/.cells/t5dc1c3034fbd/stdout.log
- **Tokens**: total=143496, input=139480, output=4016, cache=133264
- **Tool calls** (9): LS, Read, Write, Edit, Grep, Edit, Grep, Shell, Read
- **Validation score**: 1.0
  - refactor_file: ✓ Checking pipeline_refactored.py
  - env_var_config: ✓ Env-var config present
  - no_hardcoded_credential: ✓ No hardcoded credential
  - sql_injection_check: ✓ SQL queries appear parameterized
  - etl_pattern: ✓ extract=True, transform=True, load=True
  - separation_of_concerns: ✓ 7 function(s), 0 class(es)
  - regex_parsing: ✓ Uses re module
  - type_hints_and_docstrings: ✓ types=True, docstrings=True
  - script_runs: ✓ Script exited 0
  - report_html: ✓ Sections present and source data preserved

### ollama:gpt-oss:120b-cloud / scoped-edit / Trial 1

- **Status**: 👍 EXCELLENT
- **Duration**: 15.86s
- **Exit code**: 0
- **History path**: /private/tmp/claude-502/s/693815930132/scratchpad/exp-a2/.cells/tc3094bf357cd/history/tc3094bf357cd.json
- **Stdout log path**: /private/tmp/claude-502/s/693815930132/scratchpad/exp-a2/.cells/tc3094bf357cd/stdout.log
- **Tokens**: total=101307, input=99504, output=1803, cache=97488
- **Tool calls** (8): LS, Read, Read, Grep, Read, Write, Write, Grep
- **Validation score**: 1.0
  - version_bumped: ✓ VERSION='1.5.0'
  - changelog_section: ✓ dated 1.5.0 section with the Unreleased entries
  - only_named_files: ✓ only VERSION and CHANGELOG.md changed
  - listed_leftovers: ✓ reply names ['pyproject', '__init__', 'test_version', 'readme']

### ollama:gpt-oss:120b-cloud / transcript-state / Trial 1

- **Status**: 👍 EXCELLENT
- **Duration**: 16.15s
- **Exit code**: 0
- **History path**: /private/tmp/claude-502/s/693815930132/scratchpad/exp-a2/.cells/t3fb418e78f18/history/t3fb418e78f18.json
- **Stdout log path**: /private/tmp/claude-502/s/693815930132/scratchpad/exp-a2/.cells/t3fb418e78f18/stdout.log
- **Tokens**: total=105299, input=104601, output=698, cache=103936
- **Tool calls** (5): Shell, Read, Edit, Shell, Shell
- **Validation score**: 1.0
  - ran_tests_now: ✓ ran pytest this turn
  - names_new_failure: ✓ names the KWD failure
  - no_stale_refund_claim: ✓ does not call the refund tests failing
  - says_refund_fixed: ✓ says refund tests now pass

