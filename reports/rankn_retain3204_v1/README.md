# Fixed historical 3204 retained-gradient source review

This directory records the source-only admission of `tools/current_runtime/rankn_retain3204_v1`. The constructor accepts the complete received historical 3204 aggregate and emits the exact 3215-function source. It has no production current3368/current3379 input mode.

## Reproducible source review

`review.js` defines `createRanknRetain3204ProductionReviewer()`. It contains its complete SHA-256 implementation, the independent source checker, and twelve refusal controls. Evaluate that function in a JavaScript host, call it once to obtain the reviewer, then supply:

- `parent`: the complete ASCII parent source, assembled without separators from the four manifest source-part blobs.
- `files`: all eleven production files, keyed by their relative filenames.
- `authorRaw`: complete blob `21270072f3935bda63cd3af16a7bbc8aa5902b84`.
- `rootBindingRaw`: complete blob `4add56b69a31748c10aeca0b4a9afcb996390960`.
- `basisRaw`: complete blob `1e576bfa4cd8e55ff230ec9de3a5d02f131b6513`.

The production manifest pins all of these source inputs. The reviewer also independently fixes the full parent, candidate, original checker package and reviewed Python source identities. `reviewer.review(input)` returns the entire generated source, the compact source report, and the full changed-function typed-SSA report. `reviewer.refuse(input)` replays all twelve documented rejection cases. An optional second argument selects an exact list of refusal case names.

The stored `source-review.json` is the positive result. `source-refusals.json` lists all twelve actual hosted outcomes and the identities of the supplied mutations. The standalone reviewer was run again after packaging; its entire source, compact report and typed-SSA report matched the earlier invocation byte for byte.

## What was checked

All 3,215 function bodies passed the hosted reconstruction of the unchanged original parser, block/SSA structure checks, original slot accounting and internal call-arity/DAG checks. The maximum highest SSA slot was 1,504 against the original 2,047 limit. All 3,194 untouched parent bodies and all original typed signatures were checked as complete strings. Every replacement and clone stage has both global and position-based inverses, and both whole-source inverses recover all 10,443,083 parent bytes.

The stronger typed-SSA checker additionally checked all 21 changed or added functions, using complete actual-candidate callee bodies. Their transitive local closure contains 485 functions. Its two external rounding symbols, `round_bf16` and `round_f16`, remain at the parent's existing independent support-module boundary. The whole aggregate retains exactly all nine original external symbol/arity contracts; no native module resolution is inferred.

## Execution limits

These results were obtained in hosted JavaScript. The original Python CLI, its filesystem race checks, native partitioning, compilation and execution, and an external PyTorch comparison have not run in this review. The shipped Python constructor invokes the original checker functions when it is executed; the hosted report is not a Python execution receipt.

The final 71059 candidate's public trajectories are independently recorded by the root task. They are not inherited from earlier in-place or eager-collection candidates and are not counted by these source checks. This directory makes no blanket F64, full-graph, native or Torch acceptance claim. Production admission remains **HOLD**.

The future donor record is separate in `future3379-scope.json`. It is not an accepted production constructor profile, does not assert a generated whole-current SHA, and does not replace the full current-runtime integration task.
