# Native nonzero gradient assignment for rank-N floating leaves

This additive HIA component extends the exact unified AVX2 3227 source. Opcode 92 can bind an existing plain F32/F64 tensor as the gradient of a direct requiring-grad leaf with rank 5 through 64. The two tensors must have exactly the same shape and dtype. Assignment retains the gradient Tensor itself, including its layout, physical storage, storage offset and Version; it performs no host-side numeric calculation and no gradient copy.

A repeated assignment of the already-bound tensor is a no-op. Replacing the binding retains the new tensor before releasing the previous one. Clear, lower-rank assignment, command padding, completion, error propagation and all other old functions retain their complete original bodies or fallback. The original public optional resolver is specialized only at the opcode 92 gradient argument.

This first source increments the existing single-gradient-binding contract. A tensor already bound as another leaf's gradient, a differentiable or computed gradient, and targets outside the selected direct-leaf family keep an explicit refusal. Shared gradient bindings require a further reference-count and binding-census extension; this source does not relax the original private-reference invariant.

Run `python3 -I -S -B compose.py --parent /absolute/unified3227/aggregate.hepta --output /new/output`. The source index pins every complete producer file. Composition verifies all SSA bodies, call arities, the native acyclic call graph, unchanged external dependencies, all 3,225 untouched old functions, and a complete inverse to the original source. Native execution and numerical qualification are recorded separately; this source does not claim full PyTorch coverage.
