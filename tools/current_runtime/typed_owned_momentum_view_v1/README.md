# True no-AD views of typed owned momentum

This stage composes the exact 2260 parent
`f2e8090e6bc1ca5fe3ef21f9bae708970acc9ea2a08a919f539f0742458394ae`
into the 2262 source
`7f39914d484b0e27b6a30785af3016f0961477cf53fa1207532fcc6ed52cb524`.

A momentum root may simultaneously have optimizer references and true retained
no-AD views. Its exact incoming count is `208 = 312 + 600`; counts and their
sum are bounded to 32 bits. The independent audit constraints remain
`336 <= 312` and `616 <= 600`. The unchanged full view census reconstructs
every child, requires final `616 == 600`, and clears its temporary counter.

Only `tosgd_momentum_layout`, `tosgd_momentum_valid`,
`rankn_views_base_private`, and `rankn_views_admit` change. Two new aliases
preserve the complete old view gateways. The composer reverses every byte of
the result to the fixed parent. All original retain/release/view-audit bodies,
optimizer arithmetic/configuration, F32 paths and `ua_family` remain unchanged.

No opcode is allocated. Existing opcode 159 action 2 accepts an identity
permutation of a published momentum root:

```text
(159, 1, 2, momentum, payload(u64[0,1,...,rank-1]), rank, 0, 0)
```

For tested dense shapes `[count,1,...,1]`, all strides one and offset zero,
this provides the geometry, shared Storage/Version and true retained base
relationship of an identity as-strided view. No arbitrary as-strided interface
is introduced. Reads and releases remain opcode 147 actions 2/3/5.
Opcode 147 action 6 keeps its original storage-alias contract; opcode 211
keeps its AD contract. The new admission branch requires a fully valid typed
owned state and clean audit scratch; it cannot admit an AD parameter or bound
gradient as momentum.

## Reproduce

Use fresh output directories and absolute tool paths, from the repository root:

```sh
python3 -I -S -B tools/current_runtime/typed_owned_momentum_view_v1/compose.py \
  --parent /absolute/2260/native/runtime.hepta --output /absolute/new2262/composed
python3 -I -S -B tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py \
  --runtime /absolute/new2262/composed/aggregate.hepta \
  --rng tools/current_runtime/integrated_is_set_to1317_v1/rng03.hepta \
  --owners tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta \
  --name typed-owned-momentum-view2262-v1 --prefix hiatomv --output /absolute/new2262/source
python3 -I -S -B tools/current_runtime/linker_image16_v1/portable.py \
  --manifest /absolute/new2262/source/manifest.json --source-root /absolute/new2262/source \
  --compiler /absolute/stack-module-compiler --linker /absolute/generator-session-linker-image16 \
  --output /absolute/new2262/native
```

The actual cold build used compiler
`b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f`
and image16 linker
`63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68`.
It produced 8,658,944-byte ELF
`6b024142e6d23563e77b9ee19688c676a0a1e3c6df064a0f25c34366586eebb9`
from 41 new units and one link process. No objects were reused.

The independent native lifetime gate passed 12 cases: Half/BFloat16, rank5/64,
count0/1/33, two optimizers, flattened multiple views, release of the public root
before update, optimizer destruction before the final view, exact stale-handle
refusal, late rollback, and all eight ownership tables reclaimed relative to
the exact persistent descriptor arena. It executed 540 frames, 72 exact Owner
refusals, 144 whole-Owner read-only frames, and full readback of all 1,212 Owner
observations (837,779,904 logical bytes). This native quarter-valued gate does
not execute Torch. Its full report SHA is
`88216525d923634bba104e4d6b26febeb5983ade7b333a46b212b5d941f411b3`.

The separate unmodified actual-Torch 168-case gate has a separate result and
identity; it is not implied by this source/build receipt. No historical
qualification, original F32 long-schedule completion or full PyTorch
compatibility is transferred.

The first draft of the new lifetime test incorrectly demanded destruction of
persistent descriptor-page allocator rows. Its final assertion failed on the
two expected page/hold rows after successful native cleanup. That diagnostic
is retained. The corrected gate calls the unchanged original
`arena.inspect(reclaimed=True)`, proving the complete page/hold bijection
and rejecting every additional live object in all eight tables.

