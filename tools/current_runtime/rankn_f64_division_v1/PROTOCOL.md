# Opcode 166: rank-N F64 true division

Requests use one eight-word little-endian command record.

| Word | Meaning |
| --- | --- |
| 0 | `166` |
| 1 | Protocol version `1` |
| 2 | Action `1`: true division |
| 3 | Left public Tensor handle |
| 4 | Right public Tensor handle |
| 5–7 | Zero reserved words |

Both operands must be admitted live CPU F64 tensors without gradient state or
operation history. Roots, retained-root views and the same handle on both sides
are accepted. Rank is 0–64; shapes must broadcast and satisfy the inherited
checked geometry, storage and allocation bounds.

A successful response has opcode 166, status zero, the fresh result handle and
no extra payload. Existing opcode 147 returns metadata and logical data. The
output has independent Storage and Version, Version zero, offset zero and the
inherited dense/channels-last/broadcast output layout. Inputs remain unchanged;
outputs survive both input releases and are reclaimed on final release.

The HIA value helper calls the existing integer IEEE binary64 `f64_scalar_binary` action 4 for
ordinary division: nearest, ties to even, including gradual underflow and
overflow to infinity. A NaN input preserves its sign/payload with the quiet bit
set; the left operand wins when both are NaNs. Zero/zero and infinity/infinity
produce the x86 negative indefinite `0xfff8000000000000`. The sign of other zero and
infinite results is the XOR of input signs. These rules are compared with the
fixed AVX2 PyTorch CPU implementation in the accompanying test population.

Invalid version/action/reserved words return status 7. Missing or released
handles return 1, incompatible shape returns 2, and actual allocation failure
returns 3. Rejected complete packets roll back every Owner byte and publish no
partial results.

This interface has no Python scalar conversion, mixed dtype promotion, `out=`,
in-place variant, `rounding_mode`, device transfer or automatic differentiation.
It does not close the complete PyTorch `div` declaration contract.
