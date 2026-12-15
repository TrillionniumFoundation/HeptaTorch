# Typed view-chain Add output layout 2077 — source successor

This independent candidate repairs the forward Add output geometry on frozen 2075 V2. It retains all arithmetic, backward, Version, transaction, release, and existing finite-domain predicates. The 119 observed full-17-field differences in the parent are preserved as failures; no expected result or strict comparator is weakened.

## Exact implementation

The locked upstream is PyTorch commit d0f2af8b66b20da4baa50644c0cd3f887a2eae2e. TensorIterator.cpp, c10/core/Contiguity.h, and BinaryOps.cpp are included in full with their original successful fetch SDKs.

The existing Add domain is CPU Half/BFloat16, equal shapes, rank 5 through 64, and the original accepted bounded view chains. The new allocator first creates the original canonical fresh output. Empty and jointly C-contiguous inputs retain canonical output strides. The non-overlapping-dense fast path copies strides only when both complete operand stride vectors agree. Otherwise the implementation performs the locked TensorIterator left-then-right ambiguous insertion sort and computes the dense output strides in inverse permutation order. Rank-4-only ChannelsLast is outside this domain. Multiplication by the common two-byte element width preserves all stride comparisons in the admitted nonnegative bounded domain.

Two helpers are added: tad218_add_layout_compare and tad218_add_output. Only the allocation call inside tad218_create_add changes. The other 2074 old functions remain byte-identical. Existing rankn_half_arithmetic_fill/rankn_half_unary_store already address writes through the output strides and remain unchanged.

Only the newly allocated output stride vector is used as temporary permutation storage: low six bits retain an axis 0..63, high bits retain stride times 64. The original shape budget bounds each final stride by 262144; the representation fits uint64 and is decoded before the output is published. No new Owner allocation, original-input mutation, or scratch allocation is added.

## Verified source boundary

The original composer executed with exit 0. The unchanged typed-SSA checker accepted the three new/changed bodies: 54 blocks, 243 instructions, 52 calls, 86 branches, at most 15 block parameters. The original fixed Python parser and partitioner then accepted the complete candidate: 2077 functions, 22721 blocks, 89254 instructions, and 38 units. The original 16-parameter/three-result backend limits remain unchanged.

This source capsule does not confer cold, native, PyTorch, complete-custody, or full-17-field qualification. The generated source-report retains its original null actual slots; the independently executed formal parser record is provided separately. Follow-up execution evidence must bind this exact candidate.

## Retained failures and identity stages

The first generator invocation failed because a requireOp call omitted its helper argument; its complete original generator is retained, while the corrected composer and fixed parser SDKs are original actual records. The original failed SDK chunk identity is recorded without inventing a lost full SDK.

Two later local cold attempts failed the unchanged 512 MiB free-space precondition before compilation. A different tmpfs attempt lost the executor session and its output during platform replacement; its historical result remains UNKNOWN. Those execution records belong in separate continuation evidence, not in this source-only result.

Source leaf identities precede this review. Aggregate, source and upstream leaves are actual immutable Git blobs and have each been fetched in full. The review refers to those identities; the final master refers to the review. No source/master hash cycle is introduced.
