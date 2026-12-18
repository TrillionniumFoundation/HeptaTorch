# F32 double-matmul source candidate

Exact parent: the 3351 graph plus Q60 tanh source, 10970693 bytes / 8677fb3bd0043aabaa9f3aff6a8ce15f374ff91166ac1cedaefa7d3c884f2053. Two complete nonleaf-inner admission functions currently restrict dtype to F64. This producer changes only those predicates to accept dtype 0 or 4; original rank, Saved, release state, incoming-reference census, shape and other type checks remain intact.

The package freezes 21 entire existing typed contraction, multiplication, accumulation, allocation, layout and double-matmul bodies. Their F32 path executes mulf/addf, uses actual descriptor dtype widths, and allocates the actual dtype. No F64 compute-then-cast is added. A whole inverse restores the entire parent and all 3349 unrelated functions remain unchanged.

Source admission does not qualify the newly admitted graph domain. Planned independent cases cover rank5/64, left and right inner matmul, a shared inner input, two distinct inner matmuls, and both backward57/58. Numerical words, Version/layout, repeated edges, retained/freed behavior, partial58 counts and complete Owner endpoints require actual original fixed Torch comparisons. Original unary16 cases and reference remain frozen. No expected output is embedded here. Arbitrary BLAS bit matching, general layouts, late Saved errors and all PyTorch behavior are not established by this source candidate.
