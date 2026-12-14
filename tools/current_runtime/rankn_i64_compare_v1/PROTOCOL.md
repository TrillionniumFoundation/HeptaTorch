# Native rank-N I64 comparisons, wire 153 version 1

Each request is an eight-word little-endian `u64` command in the existing
HTORCH03 transaction:

| Word | Meaning |
| --- | --- |
| 0 | `153` |
| 1 | Protocol version `1` |
| 2 | Action: `1 eq`, `2 ne`, `3 lt`, `4 le`, `5 gt`, `6 ge` |
| 3 | Left public Tensor handle or a valid prior-result reference |
| 4 | Right public Tensor handle or a valid prior-result reference |
| 5–7 | Zero |

Both inputs must be CPU I64 (`dtype=2`), rank 0–64, with no gradient requirement.
The operation performs trailing-dimension broadcasting. A dimension is
compatible when equal or one side is 1; zero with 1 yields zero and zero with
another positive extent is incompatible. Inputs may share storage or the same
handle. Noncontiguous, gapped and zero-stride inputs use checked physical
addresses. Signed comparisons operate on the entire I64 domain, including
`INT64_MIN` and `INT64_MAX`, and never convert through floating point.

A successful result record has opcode 153, a fresh public Tensor handle and an
empty payload. The result has Bool dtype (`1`), one byte per element, and values
0 or 1. Metadata and logical values are read through opcode 147 actions 2 and 3;
opcode 147 action 5 releases it. Output Tensor, Storage, Version and high-rank
geometry are independently owned. Inputs and their Version metadata are
unchanged. No autograd edge is created.

The default output layout follows the inherited TensorIterator-style dimension
ordering. Channels-last, dense permutations and broadcasts retain the qualified
Torch layout. Empty permuted output uses **one-byte Bool arithmetic**, including
wrapped byte-stride and negative-stride normalization; the I64 eight-byte empty
path is not reused for that calculation. Nonempty output uses the existing
checked element-stride planner. The inherited nonempty element cap is
**16,777,216**; empty geometry and signed-stride limits remain inherited. This
is a bounded native API, not arbitrary-size PyTorch API coverage.

| Status | Meaning |
| --- | --- |
| 0 | Successful transaction |
| 1 | Invalid, stale, wrong-kind or unavailable input handle |
| 2 | Incompatible broadcast shape or inherited shape/element/stride bound |
| 3 | Actual resource/allocation refusal |
| 7 | Invalid version, action, reserved words, dtype or gradient domain |
| 9 | Internal descriptor/storage invariant failure |

Validation checks version, action and reserved words before looking up the
left and then right handle. Both lookups precede dtype admission. A failed
transaction publishes no successful prefix and preserves the complete
committed Owner mapping. Prior-result references are resolved using the
inherited protocol rules; forward references are invalid.

The outer dispatcher routes only opcode 153 to this implementation. A complete
renamed copy of the previous dispatcher preserves opcode 147–152 and all older
operations. The source composer verifies a full byte inverse to the 1,409
function parent and byte identity of its other 1,408 functions.
