# Rank-N floating-point unary operations, wire 169/170 version 1

Every request is an eight-word little-endian `u64` command inside the existing
HTORCH03 transaction. Each opcode accepts exactly one floating-point dtype.

| Word | Meaning |
| --- | --- |
| 0 | `169` for F32 (`dtype=0`, width 4), `170` for F64 (`dtype=4`, width 8) |
| 1 | Protocol version `1` |
| 2 | Action `1 neg`, `2 abs`, or `3 sign` |
| 3 | One public Tensor handle or a valid prior-result reference |
| 4–7 | Zero |

Inputs use the existing CPU rank 0–64 checked geometry and must not require
gradients. Negative strides, device tensors, other dtypes and mutation/out
variants are outside this interface. Existing tensor construction and resource
bounds still apply. No Python scalar conversion or dtype promotion occurs.

`neg` toggles the IEEE sign bit. `abs` clears it. Both preserve the remaining
payload bits, including signaling/quiet NaN payloads. `sign` returns positive
zero for either signed zero and any NaN; other positive/negative values return
positive/negative one, including infinities and subnormals.

The result is a fresh root Tensor with independent Storage, Version and any
rank-N geometry. Version and storage offset start at zero. Output layout uses
the inherited width-correct default TensorIterator planner on repeated input
geometry. The numerical loop independently follows the checked input's actual
strides, including gaps, overlap and zero strides. These internal repeated
operands do not introduce a second public argument or compute a binary result.

A successful response has the original operation opcode, a fresh Tensor handle
and an empty payload. Opcode147 actions 2/3 inspect complete metadata/data;
action 5 releases it. Inputs and retained views remain unchanged. Releasing a
public root before its view does not invalidate the view's unary operations.

| Status | Meaning |
| --- | --- |
| 0 | Successful transaction |
| 1 | Invalid, stale, wrong-kind or unavailable input handle |
| 2 | Inherited tensor shape/size/stride bound |
| 3 | Actual allocation/resource refusal |
| 7 | Invalid version/action/reserved words, dtype or gradient domain |
| 9 | Internal descriptor/storage invariant failure |

Version, action and all four reserved words are checked before handle lookup.
Failed transactions publish no partial successful prefix and preserve the
entire previously committed Owner. All parent handlers remain reachable
through complete renamed outer dispatchers.

Six large empty shapes in the original test population are accepted by the
fixed Torch reference but refused by unchanged opcode 147 before unary dispatch:
for each F32/F64 dtype, shapes `[0,2^62]`, `[2^61,0,3]`, and `[0,3,2^60]` with
their exact stored geometry. They remain explicit open constructor differences
in `tests/rankn_float_unary_v1/scope.py`; no unary success is claimed for them.
