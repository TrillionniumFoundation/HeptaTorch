# Bounded length-two expanded-axis live VJP, opcode215

This is an additive HIA source candidate on the exact current1988 runtime.
Its complete source composition and all twelve new/replaced SSA bodies have
passed the fixed source checker. Native builds and numerical qualification are
separate and are not yet claimed.

## Native behavior under qualification

The eight-u64 request has the same explicit live-view VJP operands as212:

```text
[215, 1, 1, view_handle, base_handle, seed_handle, 0, 0]
```

All original live AD-view/public leaf checks, actual view/base relation,
strict noAD seed descriptor, dtype/rank/shape checks, seed independence,
bounded nonempty contiguous base, visible view span and available Storage
checks remain byte-for-byte in the inherited admission body. The sole changed
admission call selects the original conservative nonoverlap proof or a new
proof for one expanded axis of extent exactly two. Every remaining varying
axis must satisfy the original conservative nonoverlap bound after excluding
the expanded axis. This does not admit positive-stride overlap, noncontiguous
bases, empty views or aliased seed.

The original nonoverlapping branch calls the entire unchanged raw-copy fill.
The expanded branch allocates and zeroes an independent full-base output, then
pairs logical seed coordinates along the expanded axis. Both words are
converted to Float32, summed with positive-zero initialization and converted
once to the requested Half/BFloat16 word. Each reduced value is stored at the
corresponding unique base address. All inputs remain read-only; no temporary
AD-field modification or host numerical algorithm is introduced.

The Float32 addition order and NaN conversion/selection are being checked
against a separate strict private-reference boundary population. The first
source snapshot is experimental until that check and actual native execution
complete; no result is inferred from source composition.

## Semantic basis

The fixed PyTorch2.15 implementation first reduces every varying zero-stride
axis, then applies copy/index-add to the reduced geometry. CPU Half/BFloat16
sum uses a Float32 accumulator. Simply admitting zero strides in208 would
retain its per-update reduced-precision cast and is a different algorithm.

Primary source:
[FunctionsManual.cpp](https://github.com/pytorch/pytorch/blob/v2.15.0/torch/csrc/autograd/FunctionsManual.cpp),
[SumKernel.cpp](https://github.com/pytorch/pytorch/blob/v2.15.0/aten/src/ATen/native/cpu/SumKernel.cpp).
The complete FunctionsManual.cpp basis has SHA256
`a8603d6309822a3f93fa4fcb5ada05e2f0f7e29a1b96db64fe6f59ce0c730558`.

## Complete source provenance

- Parent source: `c6c9880b122da65632044173336de67908994b665be27f54fa2862b37c6f2da9`.
- Candidate source: `278d88e07f1865358c41cf5873780c2e5caf0ed01414c02147854a06e53721e0`.
- Complete functions:1999; unchanged parent bodies:1987.
- All parent bytes are recovered by the declared complete inverse.
- Original212 dispatcher and numerical/ownership implementation remain unchanged.
- Four custom HIA files and every explicit generated body are bound by complete
  identities; composition accepts exactly the fixed1988 source.

The targeted additions are original recipe6 and18, whose recipes and historical
implementation-refusal labels remain frozen. They will receive separate
successor-scope decisions only after actual full-record execution and replay.
Automatic backward, gradient accumulation, higher derivatives and full PyTorch
compatibility remain open. Function count is not an operator-completion count.
