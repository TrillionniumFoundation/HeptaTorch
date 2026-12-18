# Original F32 sigmoid and tanh with the admitted Owner rollback

This source composes the R143 Owner fix with the R142 original-entry integer tanh source. It adds the same two whole R143 read-only predicates to all 3338 whole R142 functions, producing 3340 functions. The Owner and its three builder pin substitutions are byte-identical to R143.

The actual source gate validates the entire original R143 source package, reverses every source retarget edit, checks every inherited function, and checks all calls and SSA definitions. The nine read-only callees and ten semantic witness bodies must match the exact new parent. The original R143 source package is retained through basis-r143/source-index.json and complete archived versions of its changed files.

The predicate runs only after original Owner admission and original entry execution. It discards the trial for the same exact empty freed-root response and leaves the response unchanged. Retained roots and all other records keep their original paths.

Source and paired cold-build checks do not grant runtime or numerical qualification. The unchanged 16-case sigmoid and 16-case tanh observers and their actual fixed-Torch comparisons must be run on this combined native image. Global PyTorch completion remains open.
