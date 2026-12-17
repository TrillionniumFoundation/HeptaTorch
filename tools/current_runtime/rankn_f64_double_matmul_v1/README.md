# Native F64 rank-N two-matmul graphs

This producer extends the exact 3257 source. An outer F64 rank 5..64 matmul may
consume one or two inner F64 rank 5..64 matmuls whose inputs satisfy the complete
original direct-leaf/plain input predicates. Existing unary-prefix inputs remain
available. This bounded inner layer is frozen through full clones of both the
original direct and incoming-held node validators, preventing a recursive source
call graph or accidental admission of arbitrary-depth matmul graphs.

Before leaf gradient mutation, ordinary backward57 checks every outer and inner
Saved version and every unary-prefix input chain. Existing native contraction
kernels produce both outer derivatives. A shared inner input receives their sum
before its VJP. Distinct immediate inputs advance by decreasing descriptor id;
inner VJPs use the entire existing direct-leaf backward body. Leaf accumulation,
gradient binding, Storage, Version and Owner primitives are unchanged. External
public seeds are read; only newly allocated private derivatives are consumed.

The complete existing partial58, fill lookup and fill admission guards stay in
place. Their shared classification expands to refuse the new two-matmul graph
family, including unary suffixes, with status 7. Their old fallbacks remain whole.
A later union with the separately qualified fill/partial components must preserve
these guards outside those components and validate the exact union independently.

Source admission proves whole-parent inverse, every unchanged old function,
all new/modified SSA, all call arities and the complete source DAG. This is source
evidence only. The paired builder must independently compile all units twice.
The unchanged original16 probe, the fixed actual Torch reference and the guard
observations determine exact runtime scope. The two-matmul cases are not declared
closed until their actual native forwards, gradients and all14 fields compare.

This component does not claim arbitrary-depth graphs, new dtype families, new
partial/fill support, native second retained-backward cycles, or a full PyTorch
rewrite. The earlier 3256 fill status9 failure remains preserved.
