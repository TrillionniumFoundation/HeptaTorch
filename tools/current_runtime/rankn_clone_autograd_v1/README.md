# Native high-rank F32 clone with backward

This isolated module adds opcode **60020** to the complete 2,455-function
runtime. Its 2,477-function image constructs a real operation-17 CloneBackward
node with independent data Storage and Version and one enabled immediate
parent edge. The source values are copied by native HIA. Python emits source
and records actual observations; it computes no result values or gradients.

The original small-rank F32 clone already records operation 17. The missing
behavior addressed here is high-rank cloning of gradient-bearing tensors.
The original opcode 185 clone and opcode 60018 `to(copy=True)` admission rules
remain unchanged; both continue to refuse ordinary gradient-bearing inputs.

## Accepted graphs

The input must be a fully admitted F32 tensor of rank 5 through 64. It can be
an existing contiguous leaf with at most 256 logical elements, or an existing
opcode-60016 strided view chain. The existing chain limits remain in force:
at most eight view edges, contiguous intermediate inputs with at most 256
logical elements, and a final source with at most 4,096 logical elements.
Noncanonical singleton strides, nonzero offsets, empty shapes, transposed
final sources, positive overlap and zero strides retain their full geometry.

The result is an independent dense copy in preserve or contiguous format.
Forward values are copied as bits, including signed zeros, infinities and
NaNs. Backward requires an existing finite, contiguous, no-AD F32 seed with
the exact copied shape. It applies the identity VJP to a leaf source or feeds
the same seed through the existing, unchanged strided-chain contribution
function. The root gradient uses the existing layout, accumulation, public
retention, clear and Version contracts.

The copy itself is not admitted as another copy's parent or as a strided-view
base. Other dtypes, rank 0 through 4 in this new entry, noncontiguous root
leaves, retained nonleaf gradients, arbitrary mixed-operation graphs and
higher-order differentiation remain outside this entry's stated scope.

## Wire contract

Each command is eight little-endian unsigned 64-bit words:

```text
[60020, 1, action, handle, argument4, argument5, 0, 0]
```

| Action | Behavior | argument4 | argument5 |
|---|---|---|---|
| 1 | Construct differentiable clone | 0 preserve; 1 contiguous | 0 |
| 2 | Backward with an explicit seed | Seed handle | retain_graph 0 or 1 |
| 3 | Acquire the root leaf's actually bound gradient | 0 | 0 |
| 4 | Clear the root leaf's gradient binding | 0 | 0 |
| 5 | Read all rank-N metadata | 0 | 0 |
| 6 | Read all logical value bytes | 0 | 0 |
| 7 | Release one public reference | 0 | 0 |

Actions 3 and 4 take the root leaf handle, not the copy handle. A released
public handle remains inaccessible even when a graph privately retains its
Tensor. Backward continues through that private edge. Malformed headers are
checked before lookup; failed frames publish no partial results and retain
the complete committed Owner and its pointer.

## Ownership and complete source inverse

Six existing functions receive additive wrappers. Their entire original
bodies remain under `rankn_clone_ad_previous_*` aliases:

- `command` adds the separate endpoint.
- `private_tensor`, `rankn_descriptor_valid` and
  `u1542_rankn_adview_or_original_descriptor_valid` admit only fully validated
  operation-17 copies after the original path has refused them.
- `dtype_original_graph_node_release` sends the new copy through the existing
  ordered destructor. Its Tensor row is released while the parent edge is
  still valid; parent destruction is queued afterward.
- `strided60015_leaf_structure` keeps its complete original fast path. A
  narrow fallback handles a real copy edge without inventing a view-root hold.
  The fallback retains every other original structural predicate and counts
  live operation-17 and operation-44 edges, true root-view references and
  parent generations. Internal references must equal their actual owners.

The new copy validator checks the complete geometry and descriptor, exclusive
compact data Storage, exclusive Version, absence of Saved/ViewInfo/gradient
holds, an older live immediate parent, equal shape and separate Storage and
Version identities. Its structural phase cannot recurse into source or
private admission. Full source admission happens afterward.

`compose.py` regenerates every HIA function, checks complete reversible
specializations and all native dependencies, preserves every other parent
function, and reconstructs the complete supplied parent byte for byte.
`--expected-parent-sha256` supports later composition whose required native
bodies remain exact; the endpoint must still be unused.

```sh
python3 -I -S -B tools/current_runtime/rankn_clone_autograd_v1/compose.py \
  --parent PARENT_AGGREGATE \
  --expected-parent-sha256 PARENT_SHA256 \
  --output FRESH_SOURCE_DIRECTORY
```

The exact initial parent SHA256 is
`b2b8a09c6c7bc492788425907b16a2a6b908717d3882a39351f68b256103ad3e`.
Partition the aggregate with the existing portable partitioner and compile
all units with the pinned module compiler and image16 linker. A source
inverse or cold build alone does not qualify numerical or ownership behavior.
The actual differential gate and recorded scope are in
`tests/rankn_clone_autograd_v1/`.
