# Rank-N I64 single-dimension reductions: opcode 151, version 1

The existing `HTORCH03` packet carries this 64-byte command record:

```text
[151, 1, action, input_handle, dim_i64_bits, keepdim, 0, 0]
```

`dim_i64_bits` is the raw two's-complement representation of one signed 64-bit
dimension. `keepdim` is exactly 0 or 1. The operand is a live public CPU I64
Tensor (`dtype=2`) with both gradient-data and requires-grad fields zero. Its
rank, shape, nonnegative strides, storage and offset must satisfy the unchanged
opcode 147 descriptor and geometry rules. Rank 0 through 64, broadcast strides,
permutations, gaps, singleton axes and shared input Storage are supported within
that existing finite geometry domain.

| Action | Operation | Arithmetic | Selected dimension has extent zero |
| --- | --- | --- | --- |
| 1 | `sum` | Addition modulo 2^64 | Fill every output element with 0 |
| 2 | `prod` | Multiplication modulo 2^64 | Fill every output element with 1 |
| 3 | `amin` | Signed I64 minimum | Status 2 |
| 4 | `amax` | Signed I64 maximum | Status 2 |

For positive rank, dimensions in `[-rank, rank-1]` are valid and negative
dimensions are normalized by adding the rank. `keepdim=0` removes the selected
axis; `keepdim=1` replaces its extent with 1. For a scalar, only dimensions 0
and -1 are valid. Its effective reduction extent is 1 and its result remains
rank 0 for either keepdim value.

An empty selected axis makes `amin` and `amax` invalid even when another empty
axis would also make the result empty. If the selected extent is positive and
another axis is zero, all four operations return an empty Tensor. Such an empty
result performs no input element reads. Sum and product over a zero selected
extent also perform no input element reads, including when they must fill a
nonempty output with identity values.

Each successful result is a fresh I64 Tensor with canonical C strides, offset
0, a distinct data Storage and a distinct Version initialized to 0. Rank above
4 has its own separately held geometry allocation. There is no gradient, view
or graph edge. All operand descriptor, geometry, physical data and ownership
regions remain unchanged. No input Storage reference is acquired for the
result. Releasing input aliases does not destroy the result.

The success response has no payload:

```text
[151, 0, fresh_result_handle, 0]
```

Query, read, alias, copy and release results through the unchanged opcode 147.
Existing request-local handle references allow a result or input created by an
earlier command in the same packet to be used by opcode 151.

## Validation order and statuses

1. Version 1, action 1–4, keepdim 0/1 and both zero reserved words are checked
   before input lookup. A malformed header returns status 7.
2. `rankn_lookup` validates the public input and its complete descriptor,
   geometry hold and Storage relationship. Invalid, stale or wrong-kind public
   handles return status 1; an invalid internal relationship returns status 9.
3. A successfully looked-up Tensor must be dtype 2 with no gradient data or
   requires-grad flag. Otherwise status 7 is returned.
4. An invalid signed dimension returns status 2. Empty selected-axis extrema
   return status 2 before output allocation.
5. Output shape is formed in a fresh temporary geometry allocation. Its
   nonzero element count must not exceed 16,777,216. Its canonical element
   strides must fit nonnegative signed 64-bit metadata. Violations return
   status 2. The count check is zero-aware, but a zero count does not waive
   the stride check. Allocation failure may precede these shape checks.
6. Native allocation failure retains status 3. Unexpected checked addressing,
   descriptor or construction failures return status 9 while preserving any
   earlier error.

A refused packet returns its packet-level error and zero response records.
The existing transaction restores the complete committed Owner, including when
earlier commands in that packet allocated a result or changed an older Tensor.
No opcode 147–150 body, older rank restriction or earlier refusal is relaxed.

## Addressing and numerical behavior

For each logical C output index `i`, let `inner` be the product of source
extents after the selected dimension and `extent` its selected size. The first
input logical index is `(i // inner) * extent * inner + (i % inner)`; successive
reduction inputs add `inner`. The admitted nonempty input count bounds these
index products. Every physical read additionally calls the inherited checked
rank-N offset helper with the actual live Storage capacity after the input
byte offset. The scalar path uses `inner=extent=1`.

Every output write uses its actual validated geometry and live data capacity.
The sum/product accumulator is a raw 64-bit word. Extremes compare signed I64
values, including `INT64_MIN` and `INT64_MAX`. There is no intermediate
contiguous copy and no host-side numeric callback.

This interface implements one dimension for CPU no-gradient I64. It does not
add a dimension list, dtype override, mixed dtype, floating-point reduction,
out/in-place variants, autograd or device execution. The fixed geometry bounds
are explicit and do not claim universal upstream operator equivalence.

## Fixed upstream semantics

The source interpretation is pinned to PyTorch commit
`d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`:

- [`WrapDimMinimal.cpp`](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/c10/core/WrapDimMinimal.cpp)
  treats a scalar as rank 1 for dimension validation.
- [`ReduceOpsUtils.h`](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/native/ReduceOpsUtils.h)
  forms the reduced shape, checks empty selected dimensions and requests fresh
  contiguous output for strided reductions.
- [`ReduceOps.cpp`](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/native/ReduceOps.cpp)
  applies these rules and the empty sum/product identities.

Exact Git blob identities, byte counts and SHA-256 hashes are recorded in
[primary-sources.json](evidence/primary-sources.json). Actual Torch observations
and native qualification are tracked separately from source interpretation.
