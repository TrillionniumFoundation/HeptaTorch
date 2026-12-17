# F64 rank-N matmul unary suffix candidate

This component extends the exact combined 3216 AVX2 source. The intended public
scope is an existing rank 5 through 64 F64 direct-leaf matmul followed by one or
more tanh or sigmoid operations through opcode 170, and ordinary backward 57.

The implementation retains the original matmul values, gradient contraction,
leaf accumulation, and math kernels. Native unary derivatives propagate into
the existing matmul backward. Every Saved version is checked before any leaf
update. The original incoming-edge census, Owner tables, extended geometry,
Storage and Version checks remain active. New temporary gradient tensors are
unpublished and collected by the original command cleanup.

The direct-leaf matmul input predicate, opcode 202 actions 1 and 5, fill entry
points, partial backward, graph edge enumeration, and general public lookup are
unchanged. Unary-before-matmul and matmul-before-matmul remain separate gaps.
The legacy rank-limited unary opcode 3 is not enlarged by this component.

`compose.py` verifies the full pinned parent, all complete source files, every
new or changed SSA block, call arities, the complete call DAG, and a byte-exact
parent inverse. The paired build preserves the entire previously qualified
builder and records every source-scope edit with a complete inverse. Each cold
build recompiles every unit, and both builds must produce identical complete
products. Source admission and compilation are not numerical qualification.

The separate 16-case probe retains full native requests, responses, physical
Owner snapshots, successful tensors, atomic refusals, and process termination.
It computes no expected numeric values and explicitly lists incomplete paths.
Fixed Torch comparisons and lifetime qualification must be recorded against
the newly built image before this candidate is described as passing.
