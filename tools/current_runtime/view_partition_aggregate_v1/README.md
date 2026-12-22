# F32 split/chunk multi-output autograd

This capsule gives tracked, inline rank-1 through rank-4 F32 `split` and `chunk`
outputs one shared native backward node. Independent narrow nodes produce the
right numerical gradient but can accumulate into an upstream leaf twice,
making its first gradient Version 1 instead of Torch's Version 0. The shared
node assembles the disjoint output gradients once and sends one owned gradient
to its parent. `tensor_split` deliberately keeps independent narrow nodes.

The implementation and all gradient arithmetic run in HIA. Python constructs
the partition tuple and encodes native commands; it does not calculate a VJP.

## Qualified result

The frozen standalone image is
`23895d07e6e1052c31ae3e13341e7185e92baf2ba84d2cbf35d694d88ebe0084`.
Its complete source SHA-256 is
`7d0a9df72b21eb69c2852a781ee712ff8788b739e7b75c65d904d1daeafe04a7`.
It was cold-built from 3,880 complete core functions in 31 units with the
original compiler, linker, stack inspector, and all 14 original resource
limits. No object was reused. Actual ELF undefined-symbol relocations total
32,718, leaving 50 entries below the 32,768 linker limit.

| Actual validation | Result | Complete native frames |
| --- | ---: | ---: |
| Torch 2.15.0+cpu AVX2 numerical and metadata differential | 177/177 | 20,565 |
| Native malformed-command and atomic rollback controls | 30/30 | 578 |
| Torch stale partition graphs and ordinary-view controls | 14/14 | 381 |
| Total | 221/221 | 21,524 |

The differential checks exact output and gradient bytes, dtype, shape,
strides, offset, requires-grad state, leaf state, and Version. Cases cover
rank 1–4, transposes, offset and overlapping parents, leaf and computed
parents, two outputs feeding one loss, two distinct groups on one parent,
missing outputs, empty outputs, zero-length sections, three backward
observations including gradient clearing, and raw negative-zero, quiet-NaN,
and signaling-NaN gradients. Every completed native session includes its
ownership audit and clean EOF/exit checks.

Complete transport records, reference observations, native process records,
input hashes, and client/source snapshots are in `evidence/`. The packer
reads the compressed archive back and checks every member's exact bytes.
`qualification.json` describes this standalone qualification only. Native
no-grad behavior and canonical opcode remapping are tested by the separate
joint-session integration; this standalone parent does not implement native
grad mode. This is a bounded operator improvement, not a full PyTorch rewrite.

## Native representation and protocol

Standalone command 60131 schema 1 action 3 creates a whole-input storage and
Version alias:

```text
(60131, 1, 3, public_parent_handle, normalized_axis, 0, 0, 0)
```

Its graph kind is 60135. Axis metadata occupies descriptor words at byte
offsets 64 and 176, and the construction cursor occupies offset 184. Offset
616 remains reserved for existing temporary audit state.

Existing action-2 narrow commands create the outputs on that alias. They
must use the same axis and consecutive normalized starts. The cursor moves
only after the new child passes complete validation. The frontend releases
the group's public reference after constructing its tuple; live children
retain the native graph parent.

Backward preflight requires the cursor to equal the selected axis extent.
Every live child edge must be an aligned narrow on the same axis; the group
cannot be a right-hand operand. Incomplete or malformed graphs fail before
gradient mutation. A failed frame rolls back child allocations, cursor
changes, and earlier updates in that frame.

The first child creates an owned contiguous group gradient with Version 0.
Later disjoint children copy their selected logical ranges into that gradient.
They do not add zero-padded arrays: adding positive zero would change negative
zero bits. The group VJP uses a logical start of zero, independent of the
final construction cursor, and passes the assembled gradient to its parent.

A targeted stale-refresh guard rejects newly consumed split/chunk outputs
after their base Version changes. It covers the group and its narrow
children. Already constructed losses keep their existing Saved semantics;
their backward remains valid where Torch permits it. Ordinary narrow and
generic `as_strided` views retain the prior rebasing path. Generic graph kind
44 and its VJP are unchanged.

## Source application and cold build

The input is the frozen `view_grad_version_v1` complete basis, with source
SHA-256 `227cbe61f9457bf86e9d7e4e9a5846bb837855917fdbc14e6a7a9ed438f8d548`
and manifest SHA-256
`84da7c7d589711486ab9b7fe27a4d8c47ffdeff39478e2dc5dfd8a5eea39dad2`.
All 14 changed or added complete functions are pinned in
`qualified-functions.json` and matched against the actually compiled source.

```bash
python3 -I -S -B tools/current_runtime/view_partition_aggregate_v1/build.py \
  --parent-basis /absolute/path/to/view-v7/basis \
  --compiler /absolute/path/to/stack-module-compiler \
  --linker /absolute/path/to/stack-linker-session \
  --output /absolute/path/to/new-partition-build
```

`apply.py` validates the complete parent and applies five additions and nine
replacements with inverse checks. It writes a complete source basis with all
31 units. `build.py` invokes the pinned native builder and actual ELF
relocation inspector, then compares the image and every object against
`expected-products.json`. The qualification records the completed direct
cold-builder run; the convenience wrapper is included for reproduction.

The test runners accept the actual executable, Python bindings directory,
and a fresh output directory; see their `--help` for the explicit paths.
The saved standalone test client is included in the evidence archive. The
files in `client-proposal/` are proposals for the feature-gated canonical
frontend: F32 selection/group command 61131 and expand command 61132. They
preserve native grad-mode gating and existing F64 dispatch. They are not
silently substituted into the standalone qualification.

For the newer peer runtime, `../joint_session_v1/partition.py` applies the
same complete helper bodies with surgical peer-dispatcher preservation,
explicit canonical reply remapping, and exact inverse records. The joint
mode overlay and exact `getw` localization follow that source composition.
The latter recovers linker capacity without modifying the compiler limits
or arithmetic bodies.
