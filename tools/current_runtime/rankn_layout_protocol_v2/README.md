# Chained AsStrided layouts at protocol60021

This package composes the existing chained-layout HIA implementation with the
cumulative rank-N runtime. Its wire opcode is **60021**. The published
**60017 remains argmin/argmax** in the cumulative runtime.

The independent `rankn_strided_chained_layout_v1` candidate was written against
the older2414 source, where60017 was unused. Its source and records remain
unchanged. This composition renames the complete native namespace from
`stridedlayout60017_` to `stridedlayout60021_` and changes exactly two wire
constants: request dispatch and response tag. The inverse recovers every
original kernel byte, including every arithmetic instruction.

## Actual native build

The first selected parent is the complete logical2462 source. Composition adds
22 functions, giving2484 functions, and freshly builds all44 native units.

| Identity | SHA256 |
| --- | --- |
| Selected logical2462 parent | `c30f09ad43576e5e899a2000c10a7767b627586c7f08576e11520fc663ca4f69` |
| Original2414 parent | `140cd0bc26e87a1a740aa3d4707cfd4c018ecd0a90ed821a2114cbedf7307dc7` |
| Combined2484 HIA source | `3930f8d2a08965187edef78577bb2fe2ca81b458db8a6a618ac321d006d1f1a6` |
| Combined2484 native ELF | `8cb576ed678d6d27c56667c3abfd5b8136c5797bbba566e02df5cc72108ea919` |

The original Current35 read-only closure predicate also passed on the complete
2484 source. `native-build-v1.json` records this source and cold-build result.
The1692-case numerical, ownership and journal qualification is separate. Each
combined image requires actual execution; the default runtime is unchanged.

## Native contract

```text
[60021, 1, action, handle, argument4, argument5, 0, 0]
```

The original seven actions construct a differentiable AsStrided view, run
explicit-seed backward, get or clear its root leaf gradient, read metadata or
logical bytes, and release a public handle. Arithmetic, overlap normalization,
gradient accumulation, Version refresh and graph ownership execute in HIA.

The original bounds remain: F32, ranks5–64, a contiguous root leaf and
intermediate views of at most256 elements, a final view of at most4096 elements,
and at most8 view edges. Intermediate views may overlap, have zero strides,
contain gaps or be empty. Retained nonleaf gradients, create_graph and arbitrary
mixed-operation graphs remain separate work.

Existing60017 argument reductions,60018 typed copies and60019 logical reductions
retain their complete bodies. The new dispatcher delegates other requests to
an exact alias of the selected parent's dispatcher. Four admission/release
functions gain the original layout wrappers, preserving their entire actual
parent bodies under distinct aliases. The inverse restores every parent byte.

`source-lock.json` fixes the complete original composer, emitter, kernels,
emission record, native source primitives and source checker. The source
admission records every transitive native dependency and every difference from
its historical2414 dependency. Source identity and numerical qualification are
recorded separately.

## Reproduction

```sh
python3 -I -S -B tools/current_runtime/rankn_layout_protocol_v2/build.py \
  --parent /absolute/logical2462/aggregate.hepta \
  --original-parent /absolute/chain2414/composed/aggregate.hepta \
  --compiler /absolute/stack-module-compiler \
  --linker-image16 /absolute/generator-session-linker-image16 \
  --output /new/absolute/layout2484
```

For source composition only, replace the native tool options with
`--source-only`. An explicit `--expected-parent-sha256` selects another complete
parent, retaining the full inverse, namespace, route and native source checks.
`build-derivation.json` preserves the entire logical-reduction builder under
its recorded inverse, including native tool, process and input checks.

The fixed1692 recipes and actual Torch collector remain in
[`tests/rankn_strided_chained_layout_v1`](../../../tests/rankn_strided_chained_layout_v1).
Cumulative assignments appear in
[`compatibility/rankn-extension-protocols.json`](../../../compatibility/rankn-extension-protocols.json).
