# Draft 2075 gradient provenance correction

This is an independent, inactive HIA successor of the exact 2073 source
09b4e734accbd53d363ff9a9a31dcb9a4dc51ad9. Only tad218_backward changes;
tad218_leaf_edge and tad218_gradient_policy are new. All other 2072 function
bodies and their order are unchanged. The complete inverse restores 2073.

The actual original30 log shows six nonempty direct-leaf fan-in cases with
first/recreated gradient Version 0, repeated Version 1 and canonical strides.
The other twenty supported cases have first Version 1. Two empty-root fan-in
cases preserve their noncanonical leaf strides because their last edge into
the leaf is nonempty. Runtime's original 2073 diagnostic also observed the
corresponding Version/stride disagreements; that baseline is not modified.

The draft leaves all arithmetic, finite checks, prior-gradient checks,
whole-Owner transaction handling, public/private release and dispatcher bodies
unchanged. A readonly graph-policy function chooses whether the new gradient
keeps canonical strides or receives leaf strides, and whether its original
Version 0 receives one bump. Existing-gradient accumulation remains the
unchanged typed_autograd217_accumulate operation.

The policy follows the locked wheel commit
d0f2af8b66b20da4baa50644c0cd3f887a2eae2e:
- as_strided_backward returns exclusive zeros on an empty output; otherwise
  it returns an as_strided view of its written storage.
- InputBuffer permits add_ only for a stealable Tensor with unique storage.
- CPU ReadyQueue orders ready nodes by descending sequence number.
- AccumulateGrad can detach a stealable acceptable layout, or clone according
  to the leaf's layout contract. Existing dense gradients are updated in place.

For two disjoint chains whose first shared node is the leaf, the later-created
leaf-adjacent edge reaches the leaf first. Proof: while that chain is unfinished,
one of its ready nodes has sequence at least that edge's sequence, greater than
the other leaf-adjacent edge. Parent-to-child sequence is increasing. Existing
HIA descriptor offset 320 is assigned from a checked monotonic counter at
state offset 120, and the frozen validators enforce parent UID < child UID.
This ordering is used only when the two leaf-adjacent nodes are distinct.

This draft's empty direct-leaf/mixed-depth outcomes remain SOURCE INFERENCES.
The separate immutable probe42 must supply independent actual Torch evidence
before these policy branches can be qualified or the draft finalized. It
contains both dtypes, three leaf layouts, empty direct views, mixed depths,
both operand orders and both relevant creation orders. No original30 row,
reference expectation or native comparator has changed.

Local generation and typed SSA checks actually passed: 3 changed/new functions,
57 blocks, 180 instructions, 56 calls, maximum block parameters 13. Full
aggregate inverse and all 2072 preserved bodies passed. These are source-only
checks, not a formal backend parse, cold build, native or Torch execution.
All those qualification fields remain null. The aggregate and every listed
source leaf have individually been created and read back from immutable Git.
