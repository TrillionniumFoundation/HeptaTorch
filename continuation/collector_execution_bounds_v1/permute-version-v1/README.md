# Bounded Main54 and Version16 collector entrypoints

This package binds the unchanged Main54, native Version16, and paired reference16 collectors to an outer execution limit. It does not change any Tensor implementation, numerical case, Owner comparison, original 600-second child supervision, source fixture, or original comparison predicate.

## Source finding and scope

The workflow at reviewed commit `0bc78dacd4bbdfdf3d98d4aa300c681b8ebf0db0` still invokes these three complete collectors through live `tee`. Its original inner supervisor polls a 600-second child deadline and drains child pipes, but synchronous file/console writes and the collector's own report/retention work are outside a complete collector deadline. This is a source-level blocking path; no exact stalled instruction or original job failure cause is asserted. The pending `2cf8bce8d0f8da7e3d6ae9455cde875ba6b637c0` workflow has the same complete source and was not already bounded.

## Scoped wrapper derivation

The original outer wrapper at `continuation/collector_execution_bounds_v1/outer-supervision-v1/run_bounded_collector.py` remains byte-for-byte unchanged. The new scoped wrapper derives from blob `68fdaa77e091c9357d97de5adb90718eeee4fd92` through four exact literal changes: one explanatory sentence, one closed collector-row field, strict validation of two or three integer600 child timeouts, and copying the selected list into the receipt.

All24 other complete top-level function bodies, including execution, exact owned-process cleanup, stream capture and full stream sealing, remain unchanged. The unchanged deadline exception class is also retained. No tracing, ptrace, recovered binary execution, process-group broadening, or new numerical implementation is introduced.

| Original collector | Original supervised population | Outer execution / cleanup / seal | Step limit |
| --- | --- | --- | --- |
| Main54 | one fixed Torch child and two native children; 600 seconds each | 3600 / 30 / 60 seconds | 75 minutes |
| Native Version16 | two native children; 600 seconds each | 3600 / 30 / 60 seconds | 75 minutes |
| Paired reference16 | two fixed Torch children; 600 seconds each | 3600 / 30 / 60 seconds | 75 minutes |

The derived receipt therefore records `[600,600,600]`, `[600,600]`, and `[600,600]` respectively. It validates and forwards every original argument unchanged. The original child EOF, cleanup, complete readback, and success predicates remain inside the complete unchanged collector sources.

The outer wrapper captures complete stdout and stderr directly in regular files, uses its original exact PID/starttime/pidfd ownership and SIGSTOP/SIGKILL cleanup, and performs complete stream readback in its original separately bounded sealing process. It does not relay the collector's full JSON streams to the live runner console. Its existing SIGTERM handler and failure receipts are unchanged.

The unchanged Main54 post-validation body, Version16 source-copy body, and comparison invocation use a separate 300-second `timeout --signal=TERM --kill-after=30s` envelope. Both streams and the exact exit status are retained. Exit137 is not labelled as a timeout; only timeout's124 code receives that label. The comparator step is limited to10 minutes.

## Necessary SOURCE gate

The dedicated SOURCE workflow and the early heavy-workflow gate run `check_bindings.py` under actual isolated CPython3.12. It completely verifies and copies the pinned source population, compiles every Python source and all20 embedded heavy-workflow Python blocks, replays the full wrapper forward/inverse, and verifies every unchanged supervision declaration.

It obtains the actual original child population and the600-second call from each pinned collector's AST. It then executes the real derived `load_context` for all three complete original argument lists and requires truthful3/2/2 metadata. A wrong original fixture digest must be rejected for each entrypoint. These are six admission controls; they never launch an original collector, native executable, Torch, or heptatorch. It also verifies the unchanged comparator arguments, bounded auxiliary calls, direct file capture, and75-minute step gates.

The original wrapper's broader13 process SOURCE controls are not re-run here. This package only checks the new binding/metadata boundary. Existing native case suites and numerical gates remain unchanged.

## Publication and evidence

The full proof includes both entire wrapper bodies, both entire heavy-workflow bodies, four wrapper edits, eight workflow edits, and complete forward/inverse equality. Nineteen of20 original workflow Python blocks are byte-identical. The only changed block adds the complete early SOURCE directory to the existing PAX archive input list; original numerical and source-copy bodies are unchanged.

All new physical blobs are below1MiB. The same-commit heavy checkout already includes the new namespace; its early binding gate runs before any project native build. Three collect steps and the comparator require that gate to succeed. The original archive and uploads still execute under `always()`, with the new SOURCE output added. This is configured complete retention, not a claim that a force-cancelled or lost runner actually uploaded files.

Publication stageA keeps `cancel-in-progress: false`. After root captures an actual passing SOURCE run, a separate one-line, exact-message concurrency patch can target the continuation branch with the message `Replace stalled Main54 and Version16 runs with verified bounded collectors`. No cancellation is performed or enabled by this roster.

At source publication, hosted JavaScript complete-body validation has passed. Actual CPython SOURCE execution, native execution, and Torch execution remain pending. No actual result is inferred from the source comparison.
