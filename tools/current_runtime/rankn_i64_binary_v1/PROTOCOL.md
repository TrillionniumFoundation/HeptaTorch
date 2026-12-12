# Opcode 149: explicit C-contiguous I64 broadcast arithmetic

This version extends the exact 1353-function parent without changing opcode 147
or 148. It is a CPU, no-autograd, dtype-2 (I64) interface. Every successful result
has newly allocated Tensor ownership, data Storage and Version. High-rank output
geometry has its own private hold and Storage. Both operands remain unchanged,
including when their handles are equal or they share Storage through aliases.

## Request and response

The request uses the existing 64-byte command framing:

```text
[149, 1, action, left_handle, right_handle, 0, 0, 0]
```

| Action | Operation | Arithmetic |
| --- | --- | --- |
| 1 | add | Sum of the raw I64 bit patterns, modulo 2^64 |
| 2 | sub | Left minus right, modulo 2^64 |
| 3 | mul | Product of the raw I64 bit patterns, modulo 2^64 |

On success the response is `[149, 0, fresh_handle, 0]`. The output can be queried,
read, aliased and released using opcode 147. On failure the response is
`[149, status, 0, 0]`; the existing packet transaction restores the Owner state.
The usual request-local handles are accepted through `rankn_lookup`.

## Geometry and layout

Input ranks may be 0 through 64. Broadcasting aligns dimensions from the right.
Missing leading dimensions act as size 1. An axis is compatible when the sizes
are equal or one is 1. In particular, size 0 combined with size 1 produces size 0;
size 0 combined with a size greater than 1 is incompatible.

The result rank is the larger input rank. Its shape is the right-aligned
broadcast shape. The input sizes, nonnegative strides, offsets and storage spans
must already satisfy the unchanged opcode-147 descriptor contract. Arbitrary
admitted gaps, permutations, singleton strides and overlapping or zero strides
are accepted as read-only operand layouts.

**The output layout is explicitly fresh C-contiguous**, with storage offset 0.
Starting at the last axis, the stride is 1 and each preceding stride multiplies
the next stride by `max(next_size, 1)`. Each stored stride must fit signed 64-bit.
This finite interface does not claim PyTorch TensorIterator's default output
stride or preserve-format behavior. Independent reference evidence must retain
the original PyTorch result strides and contiguity, and separately record the
explicit C-contiguous conversion used for this interface's output comparison.

The output element count is checked after a complete scan for zero dimensions.
Nonempty results are limited to 16,777,216 elements, as in opcode 147. Empty
results have count 0, fresh Storage and Version, and no operand data is read.
Empty shapes whose canonical C strides cannot be represented are rejected.
The unchanged runtime resource limits may reject an otherwise admitted shape.

Every nonempty operand read uses the published checked broadcast-offset helper
with the actual live Storage byte length minus the descriptor byte offset,
divided by 8. Its encoded offset must be nonzero before a read occurs. All output
writes target the new dense allocation; no input Storage or Version is modified.

## Validation order and status codes

| Order | Check | Failure status |
| --- | --- | --- |
| 1 | Version is 1, action is 1..3, final three words are zero | 7 |
| 2 | Resolve left handle and validate its descriptor | 1 for invalid/stale/wrong-kind handle; 9 for invalid descriptor |
| 3 | Resolve right handle and validate its descriptor | 1 or 9 as above |
| 4 | Left, then right, is dtype 2 with no gradient data or requires-grad flag | 7 |
| 5 | Allocate at most 1,088 bytes of temporary output geometry | Existing resource status 3 |
| 6 | Shape compatibility, output count, signed-64 C strides | 2 |
| 7 | Result allocation or owner capacity | Existing resource status 3 |
| 8 | Internal offset, storage or newly constructed descriptor invariant | 9 |

The first existing error remains authoritative. Allocation is transactional:
failure after scratch geometry or result allocation is rolled back with the
whole packet. Exhausted resources can reject scratch allocation before shape
validation. No division, scalar promotion, alpha, in-place operation, out
argument, mixed dtype, autograd or GPU behavior is included in this version.
