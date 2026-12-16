# CloneBackward on the complete logical/layout runtime

This source composer adds the frozen opcode-60020 clone module to the exact
2,484-function runtime containing logical reductions and opcode-60021 chained
layout autograd. The result has 2,506 functions. It changes no mathematical
kernel and does not extend clone's supported graph domain.

The composer first executes the complete original 2,455-to-2,477 clone
derivation, including its unchanged dependency lock and byte-for-byte parent
inverse. It separately rebuilds logical 2462 from the original 2455 source,
then runs the original 2414 layout derivation and its 60021 migration on 2462.
The resulting complete source must equal the supplied 2484 parent exactly.
Every original proof input remains bound by its full file digest.

## Shared functions

The current 2484 parent differs from 2455 in exactly five existing functions:

| Function | Complete original 2455 body retained in 2484 |
|---|---|
| `command` | `rankn_logical_reduce_previous_command` |
| `tensor_row_release` | `stridedlayout60021_previous_tensor_row_release` |
| `dtype_original_graph_node_release` | `stridedlayout60021_previous_graph_node_release` |
| `u1542_rankn_adview_or_original_descriptor_valid` | `stridedlayout60021_previous_descriptor_valid` |
| `strided60015_node_valid` | `stridedlayout60021_previous_node_valid` |

All five aliases restore the complete historical bodies with only declaration
renaming. The source receipt records every changed body and all 29 added parent
functions. Four of these changes affect direct historical clone dependencies;
each is checked explicitly after the unchanged original clone proof passes.

The six original clone wrappers are then copied without alteration. Their
`rankn_clone_ad_previous_*` aliases retain the complete **current 2484** body,
including the layout dispatch, descriptor and ordered-destruction wrappers.
The other 16 clone functions are also copied byte for byte. The unchanged
original clone inverse must recover every byte of the supplied 2484 parent.
No old file or source lock is modified.

Clone source validation still calls `stridedchain2409_view_valid`, and its
view VJP still calls `stridedchain2409_contribution`. A 60021 view whose geometry
and complete parent chain fit the old 60016 contract can therefore be a clone
source. A chain with a noncontiguous intermediate parent remains refused by
60020. A clone is still refused as another clone's parent and as a 60021 view
base. Generic query and release can use the current parent's full admission.
These cross-entry claims require the actual native gate; source reconstruction
and compilation alone do not transfer an ancestor's numerical qualification.

## Reproduce the source and cold build

```sh
python3 -I -S -B tools/current_runtime/rankn_clone_composed_v1/compose.py \
  --parent COMPLETE_2484_AGGREGATE \
  --original-parent COMPLETE_2455_AGGREGATE \
  --logical-parent COMPLETE_2462_AGGREGATE \
  --layout-original-parent COMPLETE_2414_AGGREGATE \
  --output FRESH_SOURCE_DIRECTORY
```

The complete parent SHA256 is
`3930f8d2a08965187edef78577bb2fe2ca81b458db8a6a618ac321d006d1f1a6`.
The composed source SHA256 is
`e7add973f53e3cf93e7b51efba174c60a0bed41a6d2a50c48e24c9df27e39a14`.

The unchanged Current35 read-only closure probe passes on this exact source.
Partitioning with the existing portable partitioner, prefix `clonecomposed`,
and the pinned image16 compiler/linker produces 45 fresh units. The initial
native image SHA256 is
`cbb95a8f4bf109bcaf8c361e8f4c206730ef0847500a2df29bc4f7e78f1a44d1`.
The default runtime and user CLI are unchanged by this isolated composer.
The actual original clone gate and cross-entry tests live in
`tests/rankn_clone_composed_v1/`.
