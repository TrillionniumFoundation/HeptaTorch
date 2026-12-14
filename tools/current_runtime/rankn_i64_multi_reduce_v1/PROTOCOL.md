# Rank-N I64 dimension-list reductions: opcode 152, version 1

The existing `HTORCH03` packet carries this 64-byte command record:

```text
[152, 1, action, input_handle, dimension_count, dimensions_offset, keepdim, 0]
```

`dimensions_offset` points to `dimension_count` consecutive little-endian signed
I64 words. A nonempty payload must be eight-byte aligned, lie after the entire
command table, and fit completely inside the packet. The list has at most 64
entries. An empty list requires offset zero and means **reduce all axes**.
`keepdim` is exactly 0 or 1. The successful response has no payload:

```text
[152, 0, fresh_result_handle, 0]
```

The input is a live public CPU I64 Tensor (`dtype=2`) with no gradient data or
requires-grad flag. The complete inherited opcode 147 geometry and ownership
checks apply: rank 0–64, nonnegative strides, dimension sizes 0–262,144,
logical/storage element bounds 16,777,216, and valid offset/storage capacity.
Permutations, gaps, overlapping addresses, broadcast strides, singleton axes
and input aliases work within that domain. Older bounds are unchanged.

| Action | Operation | Arithmetic | A selected axis has extent zero |
| --- | --- | --- | --- |
| 1 | `sum` | Addition modulo 2^64 | Every output value is zero |
| 3 | `amin` | Signed I64 minimum | Status 2 |
| 4 | `amax` | Signed I64 maximum | Status 2 |

Action 2 is unsupported and returns status 7. This interface does not invent a
dimension-list `prod` overload.

## Dimension and empty-input semantics

For positive rank, every dimension must lie in `[-rank, rank-1]`. Negative axes
are normalized by adding the rank. Repeated normalized axes are invalid,
including aliases such as `0` and `-rank`; dimension order otherwise does not
change the result. A scalar accepts an empty list, `[0]`, or `[-1]` and remains
rank zero for either `keepdim` value. `[0,-1]` is a duplicate, including for a
scalar. Out-of-range or repeated axes return status 2.

With `keepdim=0`, selected axes are removed in source-axis order. With
`keepdim=1`, each selected extent becomes 1. Unselected axes retain their
relative order. An empty list selects every actual axis; on a scalar it selects
no stored axes while still returning a fresh scalar with the same value.

If any selected extent is zero, sum returns zero for each output element and
extrema are invalid. The extrema refusal applies even if another unselected
empty axis would make the output empty. If all selected extents are nonzero and
an unselected extent is zero, all three operations return an empty Tensor.
Empty inputs and outputs perform no input element loads.

Every success owns a fresh Tensor, data Storage and Version. The result has
canonical C strides, offset zero, Version zero and no graph/history/view edge.
Canonical strides multiply `max(size,1)` from the last axis backwards. High-rank
geometry has its own private hold; rank at most four stores geometry inline.
The entire input-owned descriptor, geometry, physical data and reference state
remain unchanged. Output ownership does not depend on retaining the input.

## Validation order and transaction behavior

1. Version, action, keepdim and the zero reserved word are checked first;
   malformed fields return status 7.
2. A dimension count above 64 returns status 2. An invalid empty-list offset
   or nonempty payload span returns status 7, before Tensor lookup.
3. Input lookup checks its public identity and complete descriptor/storage/
   geometry relationships. Invalid, stale or wrong-kind handles return status
   1; an inconsistent internal relationship returns status 9.
4. A valid Tensor must be I64 with no gradient state; otherwise status 7.
5. Axis normalization and duplicate checks return status 2 on failure. Empty
   selected-axis extrema also return status 2 before output allocation.
6. Fresh geometry forms the output shape. Nonzero output count must fit the
   unchanged 16,777,216 bound, and every canonical element stride must fit
   nonnegative signed I64 metadata. Violations return status 2. A zero output
   count does not waive the stride bound. Geometry allocation can fail before
   these later output-shape checks.
7. Native allocation failure retains status 3. Unexpected checked addressing
   or construction failures return status 9 while retaining any prior error.

The existing packet transaction publishes either all response records or a
single packet error with zero records. A failed command restores the complete
committed Owner, including when earlier commands allocated a result or released
an input. Existing request-local handle references work for earlier command
results. Query, read, alias, copy and release use the unchanged opcode 147.

## Native algorithm

A 64-bit mask records selected normalized axes. Bit shifts use positions 0–63;
selecting all 64 axes never shifts by 64. The algorithm initializes the fresh
output to zero or the relevant signed-extrema seed, then visits each logical
input element once. It decodes the source coordinates from the last axis
backwards and maps unselected coordinates to the corresponding C output index.
Both keepdim forms have the same linear mapping because kept selected axes have
extent one.

Every actual input load resolves the input's rank-N strides and offset against
its live Storage capacity. Every output read/write uses checked output geometry
and capacity. I64 additions wrap modulo 2^64 and extrema use signed comparison.
There is no intermediate contiguous input copy, host arithmetic callback,
Python execution or imported Torch operation in the runtime.

## Fixed upstream interpretation and scope

The primary sources are official PyTorch files at commit
`d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`:

- [WrapDimUtilsMulti.h](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/WrapDimUtilsMulti.h)
  defines normalized dimension-list validation and duplicate rejection.
- [ReduceOpsUtils.h](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/native/ReduceOpsUtils.h)
  forms the axis mask/output shape and checks selected empty dimensions.
- [ReduceOps.cpp](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/native/ReduceOps.cpp)
  implements the selected sum and extrema APIs.

Exact primary-source identities are in [primary-sources.json](evidence/primary-sources.json).
Actual fixed Torch observations and native qualification are documented in the
[test gate](../../../tests/rankn_i64_multi_reduce/README.md).

This finite interface covers CPU, no-gradient I64 dimension-list `sum`, `amin`
and `amax`. Dtype overrides, floating/mixed dtypes, out/in-place forms, autograd,
devices and complete upstream operator contracts remain separate work. No full
PyTorch declaration or system completion count is increased.
