# Native HIA tril and triu

This opt-in extension adds lower and upper triangular materialization
to the fixed HIA2269 training application. Five HIA functions implement
the signed-diagonal mask, strided reads, independent contiguous output,
strict command admission and response emission. A retained dispatcher
alias preserves the complete previous command router.

The complete parent source SHA256 is
`184a9f2dca5a07c1d460b1caf53c24eff8679903fddcec64e6d1712f622f2839`.
The source composer admits exactly that 2269-function parent. It checks
every inherited non-router function byte for byte, reconstructs the
entire parent from the successor, validates unique native functions and
SSA/block arguments, and rejects unresolved native dependencies or an
existing opcode60010 route. The resulting function count is 2275;
this count is not an operator-coverage or runtime identity.

[PROTOCOL.md](PROTOCOL.md) defines opcode60010, both actions, the six
supported CPU dtypes, rank2–64, signed64 diagonals, strided and empty
inputs, ownership, refusals and independent execution requirements.
The implementation avoids diagonal-overflow arithmetic and emits exact
zero words for masked elements. It uses the parent's checked descriptor,
layout, allocation and ownership helpers.

## Source composition

Run from the repository with a fresh output directory:

```sh
python3 -I -S -B tools/current_runtime/rankn_triangle_v1/compose.py \
  --parent /absolute/path/to/exact2269/aggregate.hepta \
  --output /new/triangle-composed
```

The output is a complete `aggregate.hepta` and
`source-admission.json`. A source-admission result establishes only
the byte-for-byte composition and declared dependency checks. Native
builds and the independent Torch differential/lifecycle population
have their own records; they determine execution qualification.

## Implementation decisions

The signed ordering is implemented entirely with unsigned HIA words:
both the column-minus-row difference and the diagonal are XORed with
the sign bit before comparison. This handles both signed64 extrema
without saturating or wrapping an addition involving the diagonal.

Logical input coordinates use the parent's checked rank-N offset
iterator. The output shape is copied and its strides are reconstructed
as contiguous C order. Selected numerical words are copied without conversion. Selected Bool
bytes are normalized to 0 or 1; all discarded words are zero. Empty tensors
bypass element iteration. The public lookup rejects gradients before
allocation, so this forward path never silently drops an autograd
relationship.

The fixed Torch [triangular kernel](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/native/TriangularOps.cpp)
loads retained values through `c10::load`. Its
[Bool specialization](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/torch/headeronly/util/Load.h)
converts an unsigned-byte load to Bool. The HIA path therefore uses the
inherited checked store's Bool normalization, while all other selected
dtypes retain their original words. This source-guided correction is
subject to the independent actual-Torch population, including raw Bool
bytes and both signed64 diagonal extremes.

The default runtime and whole-PyTorch acceptance are unchanged. This
extension adds no claimed full native-schema, derivative or subsystem
closure. In-place/out variants, autograd, accelerators and Python
bindings remain separately tracked work.
