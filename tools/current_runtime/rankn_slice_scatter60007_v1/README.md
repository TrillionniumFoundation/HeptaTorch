# CPU Float32 slice_scatter60007, first source implementation

This package adds a bounded public `aten.slice_scatter` implementation to the
fixed 2387-function HIA parent. The current result is **SOURCE only**. The new HIA
has not been compiled or executed in this source qualification, and no new
official PyTorch observation has been made.

## Fixed source and complete inverse

The parent is Git blob `17a1ae4f7099c4878c27105e604e8715aa3c6bff`,
7,420,722 bytes, SHA256
`741f0cba373884735f6324eac63e0288c57783d8df207b858312662baf735d5b`.
Its complete census has no `60007` word or `slice_scatter` implementation.

The candidate is 7,436,579 bytes, SHA256
`943f9cae27d9798a520ec6b5ff8839f921a8d6837a919640f263d4b480982266`.
It contains 2,393 functions. The root dispatcher is the only changed parent
function. All 2,386 other parent function bodies, including every 60006 function,
remain byte-identical. The original root dispatcher remains complete under
`rankn_slice_scatter60007_previous_command`. `generated-v1/whole-inverse.json`
contains the complete before/after root body, all six added bodies, the parent
order and header, and every unchanged body pin. Applying that inverse restores
the complete fixed parent bytes.

## Locked upstream basis

The vendored sources are from PyTorch commit
`d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`:

- [Native schema](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/native/native_functions.yaml)
- [TensorShape implementation](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/native/TensorShape.cpp)

The public schema is
`slice_scatter(Tensor self, Tensor src, int dim=0, SymInt? start=None, SymInt? end=None, SymInt step=1) -> Tensor`.

The locked implementation clones the complete base storage with preserved
geometry, creates a slice, checks exact equality between slice and src sizes,
and copies src into that slice. The supported canonical/full-storage subset
allows the unchanged `rankn_copy_contiguous` helper to provide the complete base
copy. A new overwrite-only loop then calls the unchanged 60004 scatter-element
helper. The 60004 zero-initializing fill function is not used.

Optional start defaults to zero and optional end to INT64_MAX. Negative bounds
are relative to the selected axis size; bounds are clamped, and end before start
produces an empty slice. Negative dimensions use the existing signed dimension
normalizer. The src shape check compares every axis and rank before allocating
the copied result, so there is no src broadcasting in this operation.

## Finite implementation domain

Both public inputs must pass the unchanged 60006 noAD lookup and have CPU
Float32 dtype. The base has rank 1 through 64, exact canonical strides, offset
zero, no more than 262,144 elements, and storage capacity exactly `numel * 4`.
The src has the exact resulting slice shape. Ordinary src views with valid
nonnegative strides and offsets, zero stride, and shared input Storage remain
subject to the unchanged public lookup.

The following **finite-domain limits** are distinct from PyTorch public
argument errors. Values outside these limits receive HIA unsupported status 7;
there is no claim that PyTorch must reject them:

| Finite limit | Purpose |
| --- | --- |
| `step * canonical_stride <= INT64_MAX` | Representable selected stride |
| `clamped_start * canonical_stride <= INT64_MAX` | Representable slice offset |
| `clamped_span + step - 1 <= INT64_MAX` | Representable locked-source round-up expression |
| CPU Float32/noAD, rank at most 64, full canonical base | First implementation scope |
| No dtype conversion, AD, noncanonical/partial base, other device, or out overload | Not implemented in this version |

The source has public parameter checks for rank zero, invalid dimension,
nonpositive signed step, and src shape mismatch. Their HIA status is 2.
This is an implementation statement, not a claim of an observed native result
or equality of Python exception text. Wire-format refusal is status 7.

An empty slice leaves the complete copied base unchanged and does not read src
values. A zero element count on a different axis likewise retains an empty
copy. Base and src may share the same input Storage because the destination is
newly allocated. No source input is passed to a write operation.

## Public wire

The eight-word record is:

`[60007, 1, 1, base_handle, src_handle, signed_dim, payload_offset, 32]`

The four-word payload is:

`[presence_flags, signed_start, signed_end, positive_step]`

Presence flag bit 0 means start is present; bit 1 means end is present. Higher
bits are refused. Absent values are ignored and replaced by their public
defaults. The caller encodes default step as 1. Signed values use two's
complement in the wire's u64 words. The payload is checked against the record
floor and complete read buffer before any payload access. Response and
allocation rollback use the unchanged public owner mechanisms.

## Actual source qualification

The derived original typed checker changed only the namespace and complete
function count, with its full before/after inverse retained. It ran once with
exit 0 and both streams at EOF: seven changed/added bodies, 44 blocks, 233
instructions, 65 calls, and maximum ten block parameters.

The unchanged pinned Python parser/partitioner ran once through the unchanged
process supervisor and returned SOURCE success: **2,393 functions, 25,343
blocks, 103,316 instructions, 43 compilation units**. The complete 50-file
SOURCE output and original raw process receipt/streams are retained. No compiler
or generated runtime was run in that stage.

The source inherits descriptor construction from unchanged clone helpers.
Official output Version and `_is_view()` are **unobserved**. No numeric, metadata,
native/pure, cold-build, or official qualification transfers from 60006, 60004,
or the fixed parent.

## Next ordinary public finite coverage

After the independent new 43-unit build, the public finite suite must include
None bounds, negative bounds and dimension normalization, step greater than
axis length, empty slices preserving nonzero base values, empty non-selected
axes, src zero-stride/offset/shared-storage views, and base/src aliasing.
Public argument errors and the signed-arithmetic finite-domain boundaries must
remain separate. The first suite must observe values and all existing 17 raw
public metadata fields, with independent input/output mutation and release
orders, without internal descriptor modification.

## Local source commands

Use a new output directory for each original source invocation:

`python3 -I -S -B compose.py --parent inputs/parent2387.hepta --output NEW_GENERATION`

`node review/run_typed.cjs PACKAGE_ROOT NEW_TYPED_REPORT`

`python3 -I -S -B source_gate.py --root PACKAGE_ROOT --output NEW_SOURCE_OUTPUT`

These commands only generate or validate source. Complete original results
under `review` and `source-actual-v1` must not be overwritten or rerun as the
same process.
