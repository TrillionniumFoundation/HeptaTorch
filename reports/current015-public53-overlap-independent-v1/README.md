# Public 92 → 53: high-rank Half/BFloat16 gradient-bound leaf review

This is an independent, read-only review of the existing case 03 failure and its six captured public-53 diagnostics. It changes no HIA, client, input, registry, limit or default. It does not execute the original VM, native image or Torch again.

## Concrete finding

The original 9f61 and candidate 015 sources have identical complete bodies for all 65 selected constructor, gradient, audit and address helpers. All 274 functions actually invoked by the six public-53 diagnostics also match both complete runtime sources byte for byte.

For the recorded Half rank-5 parameter with shape [1,1,1,1,2], zero strides, requires_grad=true and a separate dense gradient:

| Captured state | Original 9f61 public 53 | Candidate 015 public 53 |
| --- | --- | --- |
| Initial complete fixture | status 0, result 1 | status 0, result 1 |
| After successful public 92 | status 9 | status 9 |
| After semantic error 611304 | status 9 | status 9 |

Each old/new pair has identical complete request, response, Owner, scratch and trace bytes. The review validates all 30 captured gzip streams through their actual CRC/ISIZE/EOF, full SHA256 and Git body identities: 21,970,664 decoded bytes. It does not infer equality from report hashes alone.

Public 92 changes exactly six aligned words relative to the original complete fixture: the temporary allocation slot at offset 80 is cleared; parameter descriptor fields +360, +384 and +392 become 1, 2 and 2; gradient descriptor fields +208 and +400 become 1 and 1. The parameter's data, geometry and version do not change. This places the first recorded failure before the new SGD update.

The subsequent 611304 frame changes momentum and also creates an additional HIA descriptor. All its recorded word differences remain in REPORT.json; this review does not claim a complete Owner rollback. The parameter and gradient descriptors remain byte-for-byte identical to their post-92 state.

## Public construction and historical contract

The exact public route corresponding to the source fixture is:

- Opcode 147, version 1/action 1, calls rankn_create_from_wire and rankn_created_result after complete wire range and reserved-word checks.
- Opcode 202, version 1/action 1, calls u1524_rankn_leaf_enable and finish_command. The unchanged current-client14 _rankn.literal_commands explicitly selects 202 for high-rank dtype 5/6. Opcode 90 is the alternative for other floating families.
- Opcode 92 resolves the actual public handles, checks gradient_leaf_state_r53_v1, and uses ranknshared3230_assign_finish. The high-rank Half assignment path calls rankn_half_gradient_operation_r54_v1(mode=0), including the complete old/new binding census and a final leaf-state validation.
- Opcode 53 calls so_audit. The unchanged Session.audit method requires result 1 and an empty payload; ordinary status 9 is an audit failure.

The source fixture itself invokes original internal construction helpers, then runs the real public entry for 92, 61130 and 53. This review establishes the exact public source route and shared helper bodies; it does not claim that a new 147/202 native construction sequence has already run.

## Candidate reuse boundary

The existing gradient_leaf_state_r53_v1 is a stronger basis for an additional audit branch than removing an overlap check. Its complete source checks the rank-5..64 domain, scanad3845_basic geometry/storage/version state, strict leaf fields, incoming roots, and scanad3845_binding. The binding checks the flag, distinct gradient node, generation, full gradient validity, positive reference count and exact shape/dtype.

The existing rankn_half_binding_census_r54_v1 additionally scans all incoming bindings, checks each binding's generation, flag, owner leaf state and dtype, verifies the exact stored incoming count, and validates the live gradient state. Its no-binding and inactive cases have separate checks.

Any HIA extension should retain the original audit path and its error state, then use a precisely scoped new predicate for the applicable high-rank dtype-5/6 plain gradient-bound leaf. The original complete geometry, metadata, binding and alias/reference checks must remain. In particular, a mere removal of rankn_as_strided_vjp_nonoverlap, count bounds or the shared-gradient census is not supported by this review.

No new branch was implemented or executed here. Wrong dtype/shape/generation, self binding, missing or inconsistent binding flags, stale Storage/Version/geometry holds, incorrect incoming counts, roots/history/reserved-field mutations, and pre-existing error state remain necessary rejection controls for an eventual change. First-trap equivalence is not established by a source read.

## Actual independent validation and evidence

READBACK_AND_REVIEW.v1.py ran once in a new local identity and exited 0: 9,175 assertions, 48 complete input files / 34,057,330 bytes, 3.313054814 CPU seconds and 3.9305611259987927 wall seconds. Its own 30 CPU / 60 wall / 512 MiB read-only budget is separate from the original VM's 90 CPU / 120 child wall / 150 outer wall / 2 GiB / 20M-step budget.

The original diagnostic request, terminal, complete stdout/stderr and all source bindings are preserved. The original terminal reports 39.360715 child CPU seconds, 41.368346646002465 wall seconds, exit 0 and both EOFs; aggregate cgroup qualification remains false.

ORIGINAL_COMPRESSED_INPUTS.json is an exact inverse carrier for all 33 selected original compressed paths (the 30 streams plus the three input Owner snapshots), deduplicated into 13 complete original gzip bodies / 214,949 bytes. It does not replace or rewrite the original gzip bytes.

REPORT.json contains the complete pair comparisons, actual trace return selections, all three original descriptors, all six-word public-92 differences and every post-611304 word difference. CONTEXT.v3.json preserves all 65 complete selected source bodies with both input pins. COMPLETE_ACTUAL_AUDIT_CLOSURE.json retains all 274 original invoked bodies. The failed case-03 report stays FAIL.

The earlier 9177 twelve-case native review observed no public-53 frame in its 2,037 frames. Neither that result nor this diagnosis grants a repaired audit, global Owner invariant, native/application result, aggregate cgroup, Core/fullSOURCE or full PyTorch compatibility.
