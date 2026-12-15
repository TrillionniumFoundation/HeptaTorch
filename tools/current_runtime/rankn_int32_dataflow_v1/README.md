# Native Int32 construction and logical dataflow source

This layer extends the explicit dtype7 / four-byte Int32 representation from
the combined nested/logical/index source. It changes four complete existing
HIA functions through five exact edits. It introduces no additional opcode,
function, external runtime dependency or numerical fallback.

| Native entry | Added dtype7 behavior |
| --- | --- |
| 147 / create | Construct raw Int32 storage and rank0–64 geometry through the existing complete scoped descriptor constructor. |
| 147 / alias | Preserve the original full alias, offset, storage-size, lifetime and Version checks for Int32. |
| 147 / copy | Copy the complete logical values into fresh contiguous Int32 Storage and Version state. |
| 230 | Read Int32 inputs for scalar any, all and count_nonzero. |
| 231 | Read Int32 inputs for dimension-selected any, all and count_nonzero. |

The original logical truth helper is retained byte for byte. It treats Int32
as an integer raw word: zero is false, every other word is true, including
0x80000000. any/all still return Bool and count_nonzero still returns Int64.
All original reduction loops, rank and output limits, storage reads and
allocation failure paths remain unchanged.

The two constructor call edits use the complete scoped constructors already
present in the Int32 parent. Their original allocation, alias, geometry,
Storage, Version and lifetime bodies remain unchanged. The original legacy
typed constructor and legacy operation guards continue to reject dtype7.
This layer does not add general Int32 arithmetic or gradients.

## Source boundary

`kernels.hepta` retains each entire derived function, including every original
statement outside the five recorded replacements. `source-edits.json` records
whole original and derived byte lengths and SHA-256 identities, exact offsets
and replacement counts. `patch.py` proves both each whole function inverse and
the complete receiving-source inverse. Every other receiving function remains
byte-identical and in its original order.

The source-only entry checks both original and derived SSA for all four
functions. Its receiving patch helper requires the entire2357 function
population, exact Int32 storage and legacy-guard bodies, the original truth
helper, all three complete scoped publication helpers, and unchanged complete
callable signatures/effects. The full
receiving composer must separately reconstruct every ancestor and re-run
its complete original inverse before applying this layer.

## Current qualification

These files are a source implementation awaiting that complete parent
integration, two independent cold builds, fresh actual-reference execution,
all original six-dtype regressions and full raw Owner replay on the new image.
The source check does not execute a native application or PyTorch and does
not transfer any predecessor result. Whole-PyTorch acceptance remains HOLD.

The planned added physical population covers all original rank/layout/pattern
combinations using Int32 zero, signed extrema and raw high-bit words; scalar
and dimension-selected reductions; aliases surviving source release; fresh
copy independence; exact mutation/version changes; late transactional refusal;
and allocation failure with same-child recovery. Existing numerical,
Owner, stream, resource and source-identity predicates remain mandatory.
