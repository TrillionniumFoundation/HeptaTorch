# Opcode165: rank-N F64 binary arithmetic

Each request uses the existing eight-word, little-endian command record:

| Word | Meaning |
| --- | --- |
| 0 | Opcode `165` |
| 1 | Protocol version `1` |
| 2 | Action: `1` add, `2` sub, `3` mul |
| 3 | Left public Tensor handle |
| 4 | Right public Tensor handle |
| 5–7 | Reserved, all zero |

Both operands must be live admitted CPU F64 tensors with no gradient state or
operation history. Existing ordinary roots and retained-root views use the
parent's complete descriptor and view admission. The same handle may be supplied
twice. Rank is at most 64, shapes must broadcast, and the inherited checked
geometry and output-element limits apply.

Successful responses use opcode165, zero status, the fresh public result handle
and no extra payload. The output receives independent Storage and Version,
Version zero and offset zero. Shapes, physical strides and logical bytes can be
read through the existing opcode147 queries. All input data, geometry, ownership
and Version state are preserved. The result remains live after its inputs are
released.

Element data use eight-byte words. Shape, stride and protocol words remain eight
bytes. Default output layout follows the parent's dense/channels-last/broadcast
ordering algorithm specialized for eight-byte operands; this interface does not
force every output to C-contiguous layout.

This version implements tensor/tensor same-dtype arithmetic with exact unit
alpha. It provides no Python scalar conversion, mixed dtype promotion, out=
argument, in-place operation, device transfer or automatic differentiation.
The separately reported finite test matrix determines the current qualification
scope. This protocol declaration alone grants no runtime qualification.

The finite qualification includes signed zero, subnormal inputs, gradual underflow,
nearest-even ties and finite-input overflow. Nonfinite inputs currently reach
the unchanged binary64 scalar helper, which canonicalizes NaNs; all Torch
backend NaN payload-selection behavior remains unqualified.
