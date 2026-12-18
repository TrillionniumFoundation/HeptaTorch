# Independent MSE leading-singleton direct-gradient review

This read-only review supports adding parent-rank equality to the existing MSE direct-gradient eligibility predicate. The complete current function bodies show a zero-initialized accumulation path and an optional first-write path; removing a leading extent-one dimension requires the former even when element counts agree.

The fixed official PyTorch sum_to source enumerates every leading dimension as a reduction axis. For nonempty broadcastable shapes, equal ranks plus equal element counts imply no broadcast axis. Same-shape and same-parent eligibility remain unchanged. The original two ordered backward edges remain separate.

The included JavaScript check actually examined 6,821 positive-shape broadcast pairs, including 388 leading-singleton edge cases. It did not execute HIA, Torch, a native binary or process-memory access, and it did not inspect the new rank-guard implementation. Scalar, empty, layout and full numerical qualification remain subject to the original gates. The original192 cases and signed-zero comparison policy must remain unchanged.
