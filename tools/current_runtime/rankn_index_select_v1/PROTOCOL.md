# Native rank-N index selection: wire 154, version 1

The complete 1,434-function candidate adds thirteen HIA functions to comparison1421.
The composer replaces only the outer dispatcher, preserves the other 1,420 parent
bodies and verifies the complete inverse to the parent source.

## Wire record

All fields are little-endian 64-bit words. The 64-byte request is:

| Offset | Field | Value |
| --- | --- | --- |
| 0 | opcode | 154 |
| 8 | version | 1 |
| 16 | action | 1, index_select |
| 24 | source | Public Tensor handle |
| 32 | index | Public I64 Tensor handle |
| 40 | dimension | Signed dimension in two's complement |
| 48 | reserved | 0 |
| 56 | reserved | 0 |

The 32-byte response is `[154, status, result_handle, 0]`. Failure returns a zero
handle. Existing framing, transactions, queries, releases and Owner audits apply.
Commands 147 through 153 retain their complete previous bodies.

## Admitted operation

Source dtypes: F32, Bool, I64, F64, F16 and BF16 (codes 0,1,2,4,5,6); rank 0–64;
no gradient state. I64 indices have rank 0 or 1. Gapped and zero-stride inputs use
the existing checked logical offset reader. Dimensions normalize against
`max(source.rank, 1)`. Negative index values are refused. Repeated indices are
accepted when below the selected extent. Every supplied index is validated even
for an empty source. A scalar source requires exactly one index and returns a
scalar; other results replace the selected extent by the index count.

The output uses fresh C-contiguous storage, offset zero and the source dtype.
For non-Bool dtypes, HIA copies the selected raw element bytes, preserving floating
point sign bits and NaN payloads without performing floating point arithmetic.
Bool follows the fixed CPU reference's copy routes described below. The operation
performs no host computation. Input storage remains unchanged. Existing
transactions roll back failures.

Status 7 covers malformed headers, unsupported index dtype and gradient state.
Status 2 covers invalid dimensions, indices, index rank, scalar index count and
unrepresentable output geometry. Internal failures use status 9. Existing
handle/allocation/framing statuses propagate.

Bounds remain rank 64, dimensions 262144, nonempty count 16777216 and nonnegative
signed64 strides, plus actual allocation/framing/Owner capacity. These bounds are
the runtime's admitted subset; they are not a claim of unrestricted PyTorch
support. Int32 indices, `out=`, autograd and device execution remain open.

## Bool storage semantics

Noncanonical Bool storage bytes are observable through this runtime's raw storage
readback. The fixed CPU reference sometimes preserves such bytes and sometimes
canonicalizes every nonzero byte to `1`. The route is part of this profile's
byte-level comparison:

| Source and dimension | Result bytes |
| --- | --- |
| Source rank 0 or 1 | Preserve selected raw bytes |
| Rank greater than 1, dimension 1, already C-contiguous source | Preserve selected raw bytes |
| Rank 2, dimension 1, at least 3600 source elements, strides `[1, size(0)]` | Preserve selected raw bytes through the upstream transpose copy path |
| Other noncontiguous source selected on dimension 1 | Canonicalize selected bytes to `0` or `1` |
| Another dimension, source and output slices both contiguous, slice has fewer than 32768 elements | Preserve selected raw bytes |
| All other copy paths | Canonicalize selected bytes to `0` or `1` |

Slice contiguity removes the selected dimension and ignores strides of singleton
dimensions. Both scalar and vector Bool loads in the upstream copy kernel
canonicalize. There is no assumed raw-byte vector prefix or scalar-tail rule.
The 3600 and 32768 boundaries come from the fixed upstream implementation and
are covered by independently collected reference cases. These raw-byte details
are qualified against the pinned CPU build, not asserted for other builds or
devices.

## Empty geometry and overflow

Output shape products are evaluated from left to right with an unsigned64
overflow check before each multiplication. A zero dimension produces count zero
only when no earlier multiplication overflowed. Thus an intermediate product of
`2^63` followed by zero is admissible, while an intermediate product of `2^64`
before zero is refused. A preceding zero suppresses subsequent product overflow,
matching the fixed CPU reference. A nonempty result must also satisfy the
runtime's 16777216-element bound.

Contiguous output strides are computed from the final dimension backward, using
`max(size, 1)` and requiring every stored stride to fit signed64. A huge empty
output whose stride cannot be represented is refused with status 2, matching the
reference's stride-overflow refusal. Empty outputs still validate every supplied
index before allocating the result. Refusals use the normal transaction rollback
path and do not publish a partially built Tensor.

Shape/index semantics were inspected in the fixed upstream
[TensorAdvancedIndexing.cpp](https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/aten/src/ATen/native/TensorAdvancedIndexing.cpp),
blob `a011d35bd5290dd74ab850bda0a1d63c0a8e8489`.
Bool copy behavior is defined by
[Copy.cpp](https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/aten/src/ATen/native/Copy.cpp),
[CopyKernel.cpp](https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/aten/src/ATen/native/cpu/CopyKernel.cpp),
[vec.h](https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/aten/src/ATen/cpu/vec/vec.h)
and [Load.h](https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/torch/headeronly/util/Load.h).
The ordered count and stride checks correspond to
[TensorImpl.h](https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/c10/core/TensorImpl.h).
Source/build success does not substitute for an executed numerical qualification
on the same native image.
