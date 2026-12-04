# Executed F64 strided unary extension

The actual common854 successor passed 480 F64 square/reciprocal/sign layout
cases (11,409 elements), 207 original dense cases, 24 control rows, and three
actual strided allocation failures followed by identical-request recovery.
447 layout/operation combinations were rejected by the exact parent and now
produce the eager Torch result with matching physical and logical bytes,
output strides, and independent ownership.

The source transformation changes `opt_in_f64_unary` only. All eight reused
numeric/layout dependencies, all unrelated functions, and the 854-function
inventory are byte-identical to the admitted parent. The cold-built native
executable is
`400238a13b8bf4b418b253fa14603cccde3b4ebc9385fc017b3223ba20f658a8`.

`summary.json` identifies the complete execution. `archive.json` records every
member's bytes and SHA-256 after reading every complete compressed member
back. The two `common854` archives retain the successful build and execution.
The other two archives preserve the earlier 851-parent build and interrupted
execution: its exit137 occurred during the old dense regression after the
new strided/control/resource stages had completed. It is not counted as a
complete pass and is not merged into the successful run's case count.

All eleven original Torch provenance expressions passed on the successful
run. The raw records preserve 5,785 candidate and 1,095 parent protocol frames.
These scoped results do not close any full PyTorch declaration or subsystem.
