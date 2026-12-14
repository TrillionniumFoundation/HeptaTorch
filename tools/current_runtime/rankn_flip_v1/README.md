# Native rank-N flip

This source extension adds a native HIA implementation of tensor reversal along
an explicit dimension list. It uses the existing rank-N object, Storage, Version,
allocation and preserve-format layout code. The coordinate reversal, input
admission and byte copies execute in HIA in the resulting static x86-64 image.

The parent is scalar1893 or a source successor retaining the complete clone
helpers required by the composer. Composition changes only the public command
router, preserves its entire old body as the fallback, and preserves every
other inherited function byte for byte. A complete source inverse is checked
during each composition. The exact supplied parent and every source input are
identified in the generated report. Parent runtime acceptance is not inherited.

## Scope

- Dtypes: F32, Bool, I64, F64, F16 and BF16.
- Rank 0 through 64, subject to the existing rank-N allocation and work limits.
- Roots and supported retained no-grad views, including transposed, permuted,
  strided, broadcast and overlapping inputs with nonnegative strides.
- A fresh independent output Tensor, Storage and Version using the existing
  preserve-format clone layout. An empty dimension list still returns a copy.
- Byte-preserving floating-point and integer reversal, including signed zero
  and NaN payloads. No floating-point arithmetic is needed.
- Canonical Bool logical bytes, zero or one. Noncanonical logical Bool bytes are
  explicitly refused because PyTorch has layout-dependent vector/memcpy flip
  paths that are not yet qualified for these raw representations. Unread padding
  bytes do not have this restriction.
- No autograd, accelerator, out variant or quantized dtype support is added.

The Bool admission scans the referenced logical values before allocating an
output. A valid nonempty source with exactly one byte of available storage needs
only one byte check: the inherited descriptor bounds prove all logical elements
refer to that same byte. This keeps broadcast allocation-failure checks bounded
without admitting an unchecked Bool value.

## Native protocol

Opcode **205**, protocol version **1**, action **1** uses one ordinary 64-byte
command record. Every field below is a little-endian unsigned 64-bit word.
Dimension payload entries encode signed 64-bit integers in two's complement.

| Word | Meaning |
| --- | --- |
| 0 | Opcode 205 |
| 1 | Protocol version 1 |
| 2 | Action 1 |
| 3 | Public input Tensor handle, including the existing same-request reference form |
| 4 | Byte offset of the dimension-list payload |
| 5 | Dimension count, 0 through 64 |
| 6 | Reserved, zero |
| 7 | Reserved, zero |

The payload starts at or beyond the end of all command records, is aligned to
eight bytes, and must fit entirely within the request. For an empty dimension
list its pointer still names a valid aligned position at or after that boundary.
Signed dimensions are normalized against the actual rank, with duplicate and
out-of-range dimensions refused before allocation.

Success returns a new public Tensor handle with no scalar payload. Error status
1 denotes an invalid or stale handle; 2 denotes an invalid dimension list;
3 denotes an actual allocation failure; 7 denotes malformed protocol or an
unsupported input; and 9 denotes an internal invariant failure. The existing
whole-request transaction mechanism rolls back earlier successful commands if
a later command fails.

The offset kernel decodes each output logical index, reverses the selected
coordinates, and checks each stride multiplication and offset addition against
the actual source storage extent. Rank-64 dimension 63 is represented by the
top bit of the unsigned dimension mask.

## Build

The builder uses the same pinned HIA module compiler, native linker and object
partitioner as scalar1893. It compiles every application unit from source and
does not reuse parent objects.

    python tools/current_runtime/rankn_flip_v1/build.py \
      --parent /absolute/path/to/scalar1893-or-successor/runtime.hepta \
      --compiler /absolute/path/to/stack-module-compiler \
      --linker /absolute/path/to/stack-linker-session \
      --output /absolute/path/to/new-cold-build

The generated source report distinguishes the inverse check from actual native
build and runtime execution. The build report alone establishes neither numerical
compatibility nor whole-PyTorch acceptance.

## Validation

The [finite test suite](../../../tests/rankn_flip_v1/README.md) compares complete
physical and logical outputs against a separately executed Torch reference,
checks real retained-view lifetimes and independent ownership, exercises strict
refusals and late-error rollback, and tests real allocation failure followed by
recovery in the same native child.

Full PyTorch declaration, derivative and subsystem completion counters remain
unchanged. This bounded operation is not a full-contract compatibility claim.
