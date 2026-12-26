# Selected-output worker: five finite tests CI candidate

This continuation package is an inactive workflow candidate for exactly the five methods already present in the pinned test source. Root controls publication and activation. The existing worker, its input, archive custody, SOURCE workflows and repository references are unchanged.

## Placement and identities

Future canonical path: `.github/workflows/hia-archive-selected-output-finite-tests.yml`.

Candidate: `continuation/main64_recovery_archive_selected_output_v1/finite-ci-v1/candidate/hia-archive-selected-output-finite-tests.yml`, Git blob `2472439cec9b7a2a77ee79b8bee79adda8c2ecec`, 5170 bytes, SHA256 `2c96a8d2dd150203b66ef6d02a15d032a12e4bf2e3da964c3f268e45d9445995`.

Worker: `continuation/main64_recovery_archive_selected_output_v1/recover_selected.py`, Git blob `f57b85196f7cf8d8d7558ec167fe981c7c993eee`, 27058 bytes, SHA256 `8053444e5c3426f7ac995769f07aa87125c41529e5405cd31407b64996b2042a`.

Tests: `continuation/main64_recovery_archive_selected_output_v1/test_selected_output.py`, Git blob `29b7dca3aeff576ba0e9ffc42ed49fb71edde124`, 4765 bytes, SHA256 `c7e5b8ed9e1a55bb0162cfc55bac5e53dc6ff68520865b6b0c6086eff5ab048a`.

## Minimal complete dependencies

The worker imports only standard-library modules at module load. The test source imports that sibling worker from its absolute path. Its worker calls are limited to WorkerBudget, fact, pin, selection_controls, select_group, select_tools and stable. The exact sparse checkout therefore contains the workflow and these two source files. Production input, custody source, original archive parts and retained recovery files are not dependencies of these fixtures.

## Exact test domain

- `test_all_six_original_selector_controls`
- `test_selected_group_complete_copy_and_independent_compare`
- `test_changed_current_body_mode_and_extra_leaf_fail`
- `test_missing_or_changed_original_still_fails`
- `test_tool_uses_full_identity_aliases_and_original755_output`

The first method invokes all six original metadata selector controls. The other methods use tiny temporary files for complete copy/readback, changed current bytes/modes/extra leaves, missing or changed or hardlinked originals, and complete tool identity aliases with0755 outputs. Subtests remain within the fixed five-method count. Extra or missing discovered methods fail before execution.

## Future execution contract

The script explicitly requires CPython3.12 with -I -S -B, isolation/debug flags and no bytecode writes. Both entire source files are read before test-module import and checked for byte length, SHA256 and Git content SHA. Exactly one suite is run. PASS requires successful execution of exactly five methods, with no skipped tests, expected failures or unexpected successes.

Normal unittest details go to real stderr and the result JSON goes to real stdout. No stream is redirected, suppressed, indexed or truncated. Hash/import/discovery errors propagate directly under set -euo pipefail. Test failure exits1 and timeout's nonzero exit is not masked. The result includes actual test counts, observed cases, elapsed time and exact source pins; production archive, production worker, custody child, SOURCE, native and full PyTorch qualification flags remain false. No PASS record is manufactured when execution aborts before the runner returns.

The test process keeps a120-second timeout with a10-second kill allowance. Each of checkout and test steps has a3-minute limit; the job has6 minutes. 130<180 and180+130=310<360 are arithmetic bounds only; runner availability, overhead and actual test duration remain unmeasured. WorkerBudget900 remains an unchanged production constant; the test subprocess has the tighter timeout.

Read-only contents permission, the fixed checkout action/ref, no persisted credentials and cancel-in-progress:false are retained. Expressions are unchanged github.ref/github.sha uses at root concurrency and step-with keys. GITHUB_WORKSPACE is read as a runtime environment variable inside run; there is no job-level runner expression.

## Derivation and current status

The complete reference is the published custody nine-test YAML aa182. Sixteen unique whole literal regions produce the new workflow; the full original/candidate YAML and forward/inverse edits are in complete-workflow-derivation.json. Every other byte is preserved. Seventy-two direct source/metadata relations passed and are recorded in SOURCE_REVIEW.json; no callable author or review entry exists.

Python import/compilation, five test methods, production archive/custody/SOURCE/native execution, workflow runs, Actions requests and ref writes are all unexecuted in this authoring task. Actual86-output run/read, full5771/2708 custody,900-second fit and full-counting-root1GiB fit remain separate pending gates.
