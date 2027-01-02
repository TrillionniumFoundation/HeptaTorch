# Independent review of F64 Adagrad public state binding

The original two-predicate F64 parameter extension has a specific scalar-step binding defect. The complete current dc5a runtime has exactly three direct callers of `adam_public_state_tensor_r46_v1`: Adam, RMSprop, and Adagrad state bind. A shared change would affect all three. The shared validator accepts a scalar F32 step, but its F64 branch requires a nonzero state slot and therefore rejects a legitimate F64 scalar step in slot 0.

The original allocator and arithmetic already have explicit F64 paths. Adagrad initializes the scalar step using the current default scalar dtype and initializes the sum using the parameter dtype. Its later state audit accepts scalar step dtype 0 or 4. That later audit is distinct from the rejecting public binder.

This delivery preserves the original two-body patch, both complete client modules, the fixed 17-case plan, the fixed Torch source, exact patch/client inverses, all three complete callers, the shared validator, relevant lifecycle providers, and the original source-only process observations. The whole-runtime source read completed with exit 0 under 10 CPU seconds, 15 worker wall seconds, 20 outer seconds, and 256 MiB. No HIA VM, native, Torch, Owner mutation, or wire execution was performed for this review.

Source owns the subsequent Adagrad-specific repair. Its declared new domain must retain full public handle resolution, private/generation checks, plain kind, rank-zero/count-one scalar geometry, and the original slot identity/retain/commit order. Nonzero moment slots must keep their original dtype and shape checks. An F64-parameter-only step repair does not qualify the separate pre-existing F32-parameter/F64-default-step combination.

The original context contains a prose claim conflating the later audit with public binding. `REPORT.json` records the correction without modifying that original context. No public numerical acceptance is claimed by this static review, and no original failure is relabeled.
