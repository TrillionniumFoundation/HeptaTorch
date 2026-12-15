# Bounded length-two expanded-axis live VJP, opcode215

This is an additive HIA source candidate on the exact current1988 runtime.
Its complete source composition and all twelve new/replaced SSA bodies have
passed the fixed source checker. Two actual native cold builds, the complete114-artifact pair, both full original24
native scopes and their complete physical replays have now passed. See the
[qualified finite scope and original evidence](../../../reports/typed_view_vjp_zero_stride_v1/qualification-1999.md).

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
- Candidate source: `59eba191ed693a64bb306f6d5376d237dc72fe231419f2ce8462110eb662ffff`.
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

## NaN correction and retained failure

The initial candidate failed the fixed original6 reference preflight before a
native numerical child was started: Half payload0x7e55 was incorrectly reduced
to0x7e00 by a cast borrowed from a different overlap path. That complete initial
source, both builds and failed preflight remain retained in their original
snapshot. The corrected candidate uses first-NaN selection in its Float32
accumulation and direct Half rounding, preserving sign and quieted payload.
BF16 sum still returns canonical0x7fc0; opposing infinities yield Half0xfe00.

An independent integer derivation agrees with all29,920 private-reference rows
and413,440 reduced output lanes plus every untouched zero slot. This is a
reference/model comparison, not native coverage. The original24 native gate
and separate complete boundary-native gate are executed independently.

Current source SHA256: `59eba191ed693a64bb306f6d5376d237dc72fe231419f2ce8462110eb662ffff`.
Both cold builds report native ELF SHA256: `8e1dff4acd9e1d656237aa553c027f2e6996dd463607258bf3b292df04a639be`.
No former source or native result is transferred to the corrected candidate.
