# Current F64 leaf zero_grad

Current3143's public opcode 8 argument gate falls through to a legacy F64 rejection. Its original zero_grad loop also clears only four bytes at each dtype-aware address. This producer repairs both operations for leaves admitted by the complete existing F64 leaf predicate (rank 0 through 4, at most 256 elements).

The F64 loop is the complete current zero_grad body with its declaration renamed and its sole put4 call replaced by putw. The original binding, retained-parameter check, gradient detachment, version-capacity check, version increment and Owner lifecycle remain byte-identical. A complete alias preserves each original public entry. The other 3,141 current functions, including Saved backward, SGD, clone chains, matmul, seed layout and release logic, are unchanged.

The complete original3143 composer runs first with all six original sources and pinned producers. The new producer then checks all 3,146 HIA functions, strict parsing, SSA, call signatures, dependency closure, all 25 inherited read-only predicates and the complete zero selection predicate. Five actual source corruptions must be rejected. Input files and all seven full source buffers are checked again after execution.

Source admission alone does not establish runtime behavior. Both actual native cold builds and the complete SGD/Saved/zero interaction suite must execute against this exact candidate before its numerical behavior is qualified. No global PyTorch coverage counter changes here.
