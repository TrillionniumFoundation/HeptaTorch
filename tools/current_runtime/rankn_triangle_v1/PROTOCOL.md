# Native triangular materialization protocol

Opcode **60010**, protocol version **1**, provides opt-in out-of-place
`tril` and `triu` on the exact 2269 parent. It uses the existing fixed
64-byte command record and transaction transport.

## Request and response

Every request consists of eight little-endian unsigned 64-bit words.

| Word | Meaning |
| --- | --- |
| 0 | Opcode 60010 |
| 1 | Protocol version 1 |
| 2 | Action: 1 for lower triangular (`tril`), 2 for upper triangular (`triu`) |
| 3 | Live public input Tensor handle, including an ordinary same-frame reference |
| 4 | Signed 64-bit diagonal encoded as its two's-complement 64-bit word |
| 5–7 | Reserved; all three words must be zero |

The response uses the inherited 32-byte header:
`(60010, status, result_handle, payload_bytes)`. Success has status 0,
a fresh public result handle and payload size 0. Failure has zero handle
and zero payload. The surrounding transaction determines whether any
preceding commands in the same frame commit.

Header version, action and all reserved words are checked before the
input handle is resolved. The request has no pointed-to payload.

## Tensor semantics

Supported dtype IDs are 0 (Float32), 1 (Bool), 2 (Int64), 4 (Float64),
5 (Float16) and 6 (BFloat16). Inputs must pass the inherited complete
descriptor validation and no-gradient admission. Rank is 2 through 64.
The existing per-dimension, element-count and allocation limits continue
to apply.

The last two dimensions are matrix rows and columns; all leading
dimensions are independent batches. Input tensors may have nonnegative
strides, nonzero storage offset, transposed dimensions, gaps, overlap or
zero strides, including a retained view whose original public handle has
been released. Empty tensors return an empty tensor of the same shape.

The result has the input dtype and shape, newly allocated contiguous
storage, storage offset 0 and an independent Version object. Its
contiguous strides use the inherited checked C-order constructor,
including the empty-dimension convention. No storage, Tensor ownership
or Version is shared with the input. Releasing or mutating either tensor
must not change the other.

For a logical row `i` and column `j`, `tril` retains the input word
when `j - i <= diagonal`; `triu` retains it when
`j - i >= diagonal`. A retained numerical element copies its complete raw word; a discarded
element receives an all-zero word. There is no floating point arithmetic,
conversion, NaN canonicalization or signed-zero conversion in this path.
Selected Bool elements are normalized by truth value: zero remains 0 and
any nonzero raw byte becomes 1. This follows the fixed Torch triangular
kernel's use of `c10::load<bool>`, whose byte load explicitly converts to
Bool. The independent actual-Torch gate checks the complete output bytes.

The implementation compares signed values by flipping the sign bit in
the unsigned order. It never evaluates `i + diagonal` or negates the
diagonal. Both signed 64-bit extrema are therefore represented without
addition or negation overflow. The matrix coordinate difference itself
is bounded by the admitted dimension limits. Empty outputs bypass the
element loop, so zero rows or columns never reach division or remainder.

## Errors and ownership

| Condition | Status |
| --- | --- |
| Invalid version, action or reserved word | 7 |
| Invalid, stale or inaccessible public handle | Existing public-lookup status, normally 1 |
| Input rank below 2 | 2 |
| Input requiring gradients, or another inherited admission refusal | Inherited admission status |
| Internal descriptor or checked-offset inconsistency | 9 |
| Insufficient Owner capacity or another allocation limit | Inherited allocation status |

No allocation occurs before input admission and the rank check. Results
are published using the unchanged native result/ownership helper. A
failed frame must preserve the full committed Owner state; any
intermediate allocations remain governed by the inherited transaction
rollback and graph collection.

## Scope

This entry implements dense CPU forward materialization through the
native binary protocol. In-place and `out=` variants, triangular
indices, backward registration, accelerator kernels and Python API
bindings have separate contracts. Inputs requiring gradients are
explicitly refused. The new ELF needs its own actual-Torch, lifecycle,
allocation-recovery and inherited-runtime qualification; source
composition does not transfer results from the parent image.
