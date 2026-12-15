# Opcode 225: private Int32 retained-view extension

The public version-1 wire format remains unchanged. Each command record contains
eight little-endian u64 words.

| Word | Direct expand (action 1) | expand_as (action 2) |
| --- | --- | --- |
| 0 | Opcode 225 | Opcode 225 |
| 1 | Version 1 | Version 1 |
| 2 | Action 1 | Action 2 |
| 3 | Public source handle | Public source handle |
| 4 | Request-buffer dimension-array offset | Public target handle |
| 5 | Target rank | Zero |
| 6 | Zero | Zero |
| 7 | Zero | Zero |

Direct dimensions retain the original signed-i64 interpretation, -1 rules,
checked request bounds, and maximum rank 64. expand_as reads the target's complete
rank and shape only after public-handle, view-admission and descriptor checks.
The target dtype does not change the source dtype or output words.

## Native route

Source admission calls the existing rankn_int32_triangle_lookup. That complete
lookup uses the existing private Int32 no-gradient policy for dtype 7 and the
unchanged old view policy for other dtypes.

The dispatcher handles these cases:

| Source dtype | Action / target dtype | Tensor function |
| --- | --- | --- |
| 7 | Either action | Complete private copy |
| Old supported dtype | Direct expand | Entire original tensor |
| Old supported dtype | expand_as, target 7 | Complete private copy |
| Old supported dtype | expand_as, old target dtype | Entire original tensor |

For a non-Int32 source in action 2, the dispatcher uses the complete old public
reader before looking at target dtype. Invalid or stale targets preserve that
reader's error. Both tensor paths retain their complete existing geometry and
admission predicates; unsupported target families or shapes remain refused.

## Result and lifetime

The result uses the unchanged opcode-225 response emitter and unchanged public
result publication. It is a retained view of the source's Storage and Version,
with a real ultimate-root Tensor reference. The complete original root-retain
function writes the root incarnation, Version snapshot and view flags; the
complete original release function later removes that hold. Source release
therefore does not invalidate a live view. Releasing one sibling does not remove
another sibling's hold.

No values are converted. Int32 element width is four bytes; shape/stride fields
remain eight-byte integers. The output preserves the original offset, expand
zero strides, empty-shape behavior and checked descriptor invariants.

No new wire opcode, session selector, resource limit, error decoder, numerical
comparator or Owner rollback exception is introduced. Native execution and
full-domain qualification remain pending for the new source.
