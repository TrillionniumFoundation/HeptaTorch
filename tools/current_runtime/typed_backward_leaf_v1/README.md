# Bounded typed automatic leaf backward (opcode 220)

This source implements a new native HIA entry for one actual op44 view graph edge leading to a Half/BF16 leaf. The caller supplies a root and explicit seed; the implementation discovers and verifies the leaf through the live graph edge and incarnation. It attaches the real leaf gradient through descriptor fields 360/384/392 and uses existing gradient and node reference counters at 400/208.

The initial domain is rank 5–64, a nonempty C-contiguous leaf of at most 262144 elements, a nonempty injective positive-stride view, and an independent noAD seed with matching shape and dtype and finite logical values. `retain_graph=True` is required. A stale view Version is refused. Multi-edge graphs and retain_graph=False are not implemented by this entry.

First backward copies the typed contribution into an independent contiguous real gradient Tensor. Repeated backward adds through F32 and rounds to Half/BF16, permitting finite overflow to positive or negative infinity. Further finite-seed accumulations preserve the infinity. Existing or resulting NaN is outside this entry's domain. Accumulation preflights all elements and Version capacity before writing the previous gradient, then bumps that gradient's actual Version once. It does not bump the leaf or seed Version.

The public gradient handle is the same underlying Tensor bound by the leaf. Clearing the leaf gradient or releasing the leaf decrements its real gradient reference. A published gradient remains alive until its public handle is dropped. The complete existing shared gradient audit still recomputes every binding and reference count. The new private and shape gateways admit only the declared typed domain and delegate existing rank<=4 cases unchanged.

## Wire records

Records are eight unsigned 64-bit little-endian words: `[220,1,action,handle,seed,retain_graph,0,0]`. Actions are 1 backward, 2 get leaf.grad (zero means None), 3 clear leaf.grad, 4 query a published gradient, 5 read its raw16 logical values, and 6 drop its public handle. Only action 1 accepts seed and retain_graph=1. Other actions require both words to be zero. Query/read responses use result=1 and the existing rankN query/raw payload. Invalid actions, reserved words, unsupported domains, or retain_graph=False refuse with the normal transactional error mechanism.

## Source validation status

The first complete source composition passed unique SSA definitions, branch arity, all declared function envelopes, absence of new external dependencies, individual full-body derivation inverses, and a byte-for-byte inverse to the fixed 1988 parent. It produces 2012 functions: 24 additions and 7 explicit shared wrappers/callee changes; the other 1981 parent bodies are byte-identical. The original F32 backward allocator, scheduler, op44 implementation, gradient accumulator, graph collector, node release, and existing opcode 212 implementation remain intact.

This checkpoint is source-only. It does not claim a successful native build, reference comparison, runtime ownership qualification, or completion of the full PyTorch rewrite. Those require the subsequent real cold builds, strict private Torch collection, numerical and Owner gates, and pure raw replay.
