# Rank-N I64 all-axis reductions: opcode 148, version 1

The request uses the existing `HTORCH03` packet and 64-byte command record:

```text
[148, 1, action, input_handle, 0, 0, 0, 0]
```

The input is a live public, no-gradient CPU I64 Tensor (`dtype=2`) admitted by
the existing opcode 147 geometry validator. Rank may be 0 through 64. Geometry
may contain zero strides, noncontiguous strides, gaps, singleton dimensions and
ordinary bounded storage offsets. The operation reduces all logical elements,
including repeated addresses introduced by zero strides, in logical C order.
It does not accept a dimension list, keepdim option or dtype override.

| Action | Operation | Arithmetic | Empty input |
| --- | --- | --- | --- |
| 1 | `sum` | Addition modulo 2^64, interpreted as signed I64 bits | Fresh scalar containing 0 |
| 2 | `prod` | Multiplication modulo 2^64, interpreted as signed I64 bits | Fresh scalar containing 1 |
| 3 | `amin` | Minimum under signed I64 comparison | Refuse with status 2 |
| 4 | `amax` | Maximum under signed I64 comparison | Refuse with status 2 |

A scalar input has one logical element. Every successful result is a fresh
public rank-0 I64 Tensor with numel 1, storage offset 0, one eight-byte Storage,
a distinct Version object initialized to 0, and no gradient, view or graph edge.
The input Tensor, its geometry, logical values, physical storage and Version
are unchanged. Shared input Storage is read without acquiring another owner.
The result survives release of the input and all input aliases.

The successful response record has no payload:

```text
[148, 0, fresh_result_handle, 0]
```

Inspect, read, copy, alias or release the result through the unchanged opcode 147
interface. A result from an earlier command in the same packet may be used with
the existing request-local handle-reference mechanism.

## Validation order and errors

1. Version must be 1; action must be 1–4; all four reserved words must be 0.
   Failures return status 7 before resolving the input handle.
2. The existing `rankn_lookup` resolves the input and validates the complete
   descriptor, geometry ownership and storage bounds. Invalid, stale or
   wrong-kind public handles return status 1. An invalid internal descriptor
   relationship returns status 9, as it does in opcode 147.
3. After successful lookup, dtype must be 2 and both the existing gradient-data
   and requires-grad fields must be 0. Otherwise the operation returns status 7.
4. Empty `amin` and `amax` return status 2 before result allocation.
5. Native allocation failures retain the existing status 3/resource behavior.
   An unexpected failure of already validated internal addressing or result
   construction returns status 9.

As with other commands, a failed transaction returns the packet-level error
and zero response records. The complete committed Owner must remain unchanged,
including when an earlier command in the packet succeeded before the refusal.
This operation does not change opcode 147 admission or legacy rank > 4 refusals.

## Implementation bounds

Rank, dimension size, logical count, storage, offset, signed nonnegative stride,
request and response limits are inherited from the exact 1347 parent. There is
no additional public raw-storage flag or new dtype. Element reads use the
existing checked rank-N logical-offset helper and the actual live Storage
capacity after subtracting the input byte offset. The reduction has one
64-bit accumulator and does not materialize a contiguous copy of the input.
Only the final scalar is allocated after the read loop completes.

This contract covers these four no-gradient CPU I64 operations. It does not
add general rank-N autograd, floating-point reductions, dimension-selective
reductions, out variants, device execution or full PyTorch declaration parity.
