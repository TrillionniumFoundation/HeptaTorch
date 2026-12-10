# Frozen mixed1052 failure and diagnosis record

The 1,092-case qualification of source 6abb1113 / ELF 4b82f963 failed at case 8 after eight complete cases. The strict gate, tolerance, cases, metadata equality, SavedTensor refusals and Owner rollback predicates remain unchanged.

A separate diagnostic executes 244 unchanged complete cases (all 122 graphs, dense singleton and direct-special geometries): 174 pass and 70 fail metadata equality. Pure physical replay verifies the numeric predicates at all 70 failed observations; it does not turn those failed gates into passes. There are 22 first-backward root-version failures in Tanhshrink-first graphs and 48 second-backward retained-stride failures.

Six actual reference hook probes preserve the entire original gradient/old-alias snapshots, storage and object relations on both backwards. Literal old retained gradient plus recorded incoming gradient reproduces the original second retained gradient, including singleton strides.

Case 702 is SiLU(input) followed by Add(n0,n0), not multiplication. Both graph1 incoming aliases borrow the public seed, so in-place accumulation is refused by the existing kind2 predicate. The generic fresh-sum path then forces contiguous layout. F32 graph3 independently lacks the noncontiguous contribution descriptor routing required by multiplication graphs.

The current edge scratch is separately allocated and has disjoint value and direct-mask regions. It may be consumed after its merge, but the canonical cache at node+160 must retain logical order: activation backwards read it as get4(cache+4*i). Reinterpreting the same cache as noncontiguous physical storage would corrupt later values. That proposal was rejected before implementation.

All reports bind the actual failed candidate. Ownership/layout successors must use an explicit identity derivative and fresh qualification. No claim of a complete PyTorch rewrite is made.
