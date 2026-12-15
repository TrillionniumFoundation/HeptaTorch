# Native rank-N roll, wire 228 version 1

One record contains eight little-endian `u64` words:

| Word | Meaning |
| --- | --- |
| 0 | Opcode `228` |
| 1 | Protocol version `1` |
| 2 | Action `1`, roll |
| 3 | Public source Tensor handle; normal same-frame references are supported |
| 4 | Absolute aligned payload offset, after the complete record array |
| 5 | Number of shifts, at most 64 |
| 6 | Number of dimensions, at most 64 |
| 7 | Reserved, exactly zero |

The payload contains all shifts followed by all dimensions. Each value is a
signed 64-bit integer represented by its original two's-complement bits. Its
entire byte extent must fit inside the request. There is no numerical host
fallback. Success returns `(228, 0, new_handle, 0)` without a payload. Existing
opcode 147 queries, reads and releases the returned Tensor.

## Argument and geometry rules

At least one shift is required. An empty dimension list accepts exactly one
shift and invokes flattening. Otherwise, shifts and dimensions must have equal
lengths. Repeated dimensions are legal and execute in the original order.

For a nonempty Tensor and explicit dimensions, each dimension must be in
`[-rank, rank - 1]`; a negative dimension wraps once. Scalars accept flattening,
but every explicit dimension fails because the fixed `TensorImpl::size` uses
`wrap_scalar=false`.

For a selected positive axis extent `n`, the fixed CPU implementation computes
`start = (n - shift) % n` and adds `n` if that signed remainder is negative. This
module implements that rule in its defined signed arithmetic domain, with
unsigned-safe operations after admission. The output coordinate `i` reads input
coordinate `(i + start) % n` on that axis. Other coordinates are unchanged.

An explicit-dimension call on a Tensor with zero elements returns a new
preserve-format clone before checking individual dimension values. Matching
nonempty shift/dimension lists can therefore contain out-of-range dimensions or
`INT64_MIN` shifts in this empty-input case. Original sizes and strides are
preserved, the output offset is zero, and its independent Storage has zero bytes.
The cardinality and protocol checks still apply.

Each explicit-dimension nonempty step chooses the same output layout rule as
the two `narrow` inputs passed to the fixed `cat` implementation. It produces
channels-last strides for rank 4, or channels-last-3d strides for rank 5, only
when both slice metadata sets suggest that format. Otherwise it produces
standard contiguous strides. This includes the empty-slice and singleton
ambiguity rules from the complete fixed `MemoryFormat.h`.

Flattening reads the original Tensor in logical row-major order. It creates an
independent rank-1 copied root and returns a real view of that root with the
original shape. The root is retained internally with no public reference. The
result has contiguous strides, except that an original empty rank-1 Tensor
preserves its original stride. This exception follows both zero-element `view`
calls in the fixed implementation. An empty input of any other rank receives
contiguous view strides, using `max(size, 1)` during stride construction.

## Storage, Version, copying and lifetime

The six dtype IDs are `0` F32, `1` Bool, `2` I64, `4` F64, `5` F16 and `6` BF16.
All results have independent Storage and Version identities from the source,
offset zero and initial Version zero. Source metadata, raw bytes and ownership
remain unchanged by roll. Mutating or releasing the original input does not
affect the returned copy. Mutating a flattened result changes its own retained
rank-1 root and the shared output Version only.

The HIA implementation uses the existing checked linear address reader and
typed bit stores. Floating-point and I64 copying does not perform arithmetic
on the values; signed-zero and NaN payload bits remain intact. Bool storage has
an additional fixed-CPU-path rule. Under the declared single-thread reference
profile, `cat` preserves raw Bool bytes on its dimension-zero memcpy path. Its
ordinary same-dtype Bool copy path canonicalizes each nonzero byte to one.
The kernel distinguishes these paths using both slice contiguity and output
memory format. A skipped empty rank-1 `cat` input disables that memcpy path.
Flattening also accounts for the prior `contiguous()` copy. Actual Torch
observations must independently verify these noncanonical Bool byte predictions;
an analytic pass is not an actual differential receipt.

Repeated-axis execution releases each intermediate copy after creating its
successor. Flattening creates a genuine retained view with the existing root
retention mechanism and drops the intermediate root's public reference. The
final output release reclaims that root as well. Full Owner census and raw
rollback checks are part of the native suite.

## Explicit native profile restrictions

The source must be an admitted no-AD rank-N descriptor with rank 0 through 64,
nonnegative signed strides and the inherited descriptor/storage bounds. Inputs
or retained roots requiring gradients refuse with status 7 before descriptor
processing; this operation does not detach a gradient-bearing Tensor.

The following are native profile restrictions, not claims that Torch rejects
the same call:

- Both argument lists have at most 64 entries.
- Axis dimensions are at most 262144, with the inherited logical element bound.
- Logical elements multiplied by the number of shifts may not exceed 16777216.
- Flattening admits at most 262144 elements because its real rank-1 root must
  satisfy the same dimension bound.
- Constructed output strides must fit in nonnegative signed 64-bit integers,
  including empty high-rank contiguous views.
- For a nonempty selected axis, `n - shift` must fit signed 64-bit arithmetic.
  A negative shift must satisfy `shift >= n - INT64_MAX`. `INT64_MIN` therefore
  refuses for every nonempty selected axis. The fixed C++ expression otherwise
  overflows its signed intermediate; a source-only analytic model cannot claim
  the behavior of that compiled domain. The actual collector preserves the
  original Torch success or error separately from this native refusal.

All argument, work and constructed-stride admission completes before new
Tensor descriptors are allocated. Every nonzero transaction status restores
the complete committed Owner bytes, length and pointer, and publishes no
partial result handles.

## Status and evidence scope

Status 1 denotes invalid or stale handles. Status 7 covers malformed protocol,
argument errors, explicit AD refusal and native profile restrictions. Actual
allocation failure retains inherited status 3. Status 9 indicates an internal
invariant failure. Python exception classes are recorded by the independent
reference collector; the wire protocol does not implement the Python API.

The complete fixed reference source commit is
`d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`. Vendored `TensorTransformations.cpp`
and `.h`, `MemoryFormat.h`, `TensorBase.h`, `TensorImpl.h`, `TensorUtils.cpp`
and `CopyKernel.cpp` retain their complete original Git blob identities and the
upstream license. The existing complete pinned `TensorShape.cpp` supplies the
`cat` layout and dispatch rules. `upstream/sources.json` records file identities.

The exact complete 2102 parent is retained by a whole-source inverse. Runtime
qualification, inherited operator acceptance, general autograd, accelerators,
Python bindings and the full PyTorch contract are separate gates.
