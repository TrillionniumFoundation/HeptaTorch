# Native F64 rank-N unary prefixes and terminal matmul

This producer extends the exact 3241 source with unary tanh/sigmoid chains rooted
in existing F64 rank 5..64 leaves. Those complete chains can be terminal matmul
inputs. The existing matmul node predicate is unchanged in bytes; its calls to
the explicitly extended input predicate now admit this bounded family.

Every unary node uses the entire existing local geometry, Saved Storage/Version,
shape, edge and incoming-census predicates. Descriptor ids strictly decrease
towards a validated leaf. Matmul inputs cannot recursively terminate at another
matmul in this component. The complete source dependency graph must stay acyclic.

Before a backward changes a leaf gradient binding, it checks every Saved version
in both unary input chains and the terminal matmul. Gradient propagation advances
the larger of the two pending descriptor ids, merging shared frontiers before
their VJP or leaf accumulation. Only newly created private derivatives are
consumed; external seeds are read and never adopted or cleared. Existing native
math, gradient binding, Storage, Version and Owner primitives remain unchanged.
Each shared prefix Saved set is released at most once in a non-retained backward.

The prior complete public opcode3/170 parser, bounded result publication,
ordinary57 entry, generic rank guards, all math kernels and opcode92 are
preserved. The original partial58 and fill admission bodies remain complete
fallbacks. New prefix graphs, including a matmul or suffix whose dependency
reaches a prefix, are explicitly refused by both entries with status 7 before
any Tensor, Saved or gradient mutation. These guards define unsupported scope;
they do not claim full partial58 or fill support for the new graph family. This component changes graph admission and backward behavior, so
prior source, build, fill, partial and numerical qualifications do not transfer.
A later union with the independent readonly fill/partial components requires
explicit alias closure and whole-Owner regressions on that exact union.

The producer checks every source input, all new and modified SSA functions, all
call arities and the complete call DAG, then recovers every byte of its parent.
The paired builder compiles every native unit twice and compares all products.
The complete original16 observations and the separately executed, fully
custodied fixed-Torch reference determine numerical qualification. Source
admission alone does not establish that qualification or a full PyTorch rewrite.

The guards must stay outside any later combined fill/partial wrapper. Their
negative protocol cases require complete Owner rollback and successful subsequent
ordinary backward on the same graph. A future implementation can replace the
boundary only after exact topology, counts, Saved versions and rollback tests.

The guarded fill lookup also recognizes the complete prefix family before the old
descriptor gate, and emits the same unsupported status 7 without admitting a
mutation. This corrects the actual 3256 negative test's status 9 at lookup; all
original 36 negative assertions remain unchanged. The 3256 failure is retained.
