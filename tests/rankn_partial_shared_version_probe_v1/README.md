# Partial58 shared graphs and late Saved version errors

This frozen new scope contains twelve shared-graph cases and eight late version-error cases at ranks 5 and 64. All tensor inputs and seeds are copied literally from the previously frozen rank-N plan. No host forward values or gradients are calculated.

Shared cases include duplicate leaf, duplicate unary, a unary with its own leaf, two unary branches sharing a leaf, a duplicated inner matmul, and an inner matmul with its own leaf. They preserve the two retained-cycle and held-gradient observations.

Version cases use one actual public no-grad fill of a saved input after both graph nodes are built. They observe first late runtime6, direct root runtime6, and the second child error under retain0 or retain1, including all leaf gradients, Saved state, seed tensors, and complete Owner lifetime. The reference runs actual Torch operations under the unchanged original full custody and process audits.

Source admission is separate from actual numerical qualification. Existing ordinary57 failures and all previously frozen sources remain unchanged.
