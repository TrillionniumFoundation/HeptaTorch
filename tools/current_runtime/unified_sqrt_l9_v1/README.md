# Explicit Intel L9 sqrt on the shared HIA image

This source layer adds the exact original thirty Intel L9 sqrt functions to
the shared 2,632-function parent and changes one word-kernel call inside
`native_f64_sqrt`. The complete previous nineteen source stages are actually
regenerated. The original 2,505-function L9 donor is also actually regenerated
from its complete original 2,475-function parent and fixed primitive producer.
Removing the new suffix and reversing the one wrapper restores every byte
of the shared parent. Both full source inverses are recorded.

All 43 functions in the new arithmetic dependency closure are inspected.
The thirteen inherited arithmetic functions must be byte-identical in the
donor and shared parent. No donor numerical result is transferred by these
checks. The whole original partition parser consumes the final aggregate;
all changed/new native SSA blocks and callees are checked as well.

All AMD-profile functions and the separate exact-RNE sqrt helper are retained
unchanged. The profile remains explicitly Intel L9; there is no automatic CPU
selection. Shared VML tanh, clone/strided-seed/retained behavior and every other
parent function are byte-identical. Existing clone60020, layout60021,
logical60024 and retained60025 routing remains unchanged.

Successful source composition is source-only. Paired cold builds and complete
product/source replay are separate gates. The combined image must then pass
the original strict sqrt51, AD597, noAD285 and route5 native/pure gates itself.
Earlier image results and the old AMD/Intel FAIL records remain unchanged.
This finite implementation and qualification do not establish full PyTorch
operator, derivative or subsystem coverage.
