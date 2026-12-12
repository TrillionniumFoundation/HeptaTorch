# Opcode 152: I64 reduction over a dimension list

The command is an HTORCH03 eight-word record. Each word is little-endian u64; dimension payload words carry signed-I64 bit patterns.

| Word | Meaning |
| --- | --- |
| 0 | Opcode 152 |
| 1 | Version 1 |
| 2 | Action: 1 sum, 3 amin, 4 amax |
| 3 | Live Tensor handle; normal in-packet references are supported |
| 4 | Dimension payload byte offset, or zero when count is zero |
| 5 | Dimension count, 0 through 64 |
| 6 | keepdim: zero or one |
| 7 | Reserved, must be zero |

A positive count requires an 8-byte-aligned, fully bounded payload after all command records. Count zero requires offset zero and selects every axis. Empty Python lists and tuples therefore use this all-axes representation; the native record does not encode their container type.

Ranks 0 through 64 use the inherited opcode-147 geometry limits. Inputs must be valid CPU signed-I64 Tensors with gradients disabled. Each negative dimension is normalized against max(rank,1). Rank-zero inputs admit dimensions 0 and -1, which refer to the same scalar dimension; duplicate normalized axes are rejected. keepdim does not add a dimension to a scalar result.

With keepdim false, selected dimensions are removed. With keepdim true, they become size one. The output is a fresh canonical C-order I64 Tensor with separate Storage and Version. Source storage and metadata are read-only. No autograd edge is created.

For sum, selecting an empty axis produces the additive identity. For amin and amax, any selected empty axis is rejected, including when another unselected empty axis would make the output empty.

| Status | Boundary |
| --- | --- |
| 0 | Successful result handle |
| 1 | Invalid, stale or wrong-kind handle |
| 2 | Invalid/duplicate normalized dimension, or selected empty axis for extrema |
| 7 | Invalid command fields/payload, unsupported dtype or gradient admission |
| 9 | Inherited internal consistency rejection |

Malformed version/action/reserved/keepdim/count/payload fields are checked before handle lookup. Axis validation follows handle and dtype admission. All failures use the inherited whole-command-transaction rollback. Resource failures retain the parent's existing codes and handling.

This record covers a finite CPU I64 native surface. It does not implement dtype overrides, out=, autograd, device execution or the full upstream schema family. Native execution qualification is pending in this source/cold increment.
