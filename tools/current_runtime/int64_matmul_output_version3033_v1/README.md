# Int64 vector-matrix output Version repair

The actual 3033 original94 suite passed native execution and zero-process replay, then failed the fixed92 strict comparison at exactly `vector_matrix.result.version` (native 0, fixed PyTorch 1). The failed execution and its complete reports remain unchanged.

This package inserts one call to the existing whole `matmul_output_version(s,result,left,right)` helper at the beginning of the fresh Int64 result fill block. The helper checks left rank 1 and right rank 2 and bumps the result Version. All 15,866 original constructor bytes and every other function are preserved by a complete inverse. It changes no arithmetic, shape, dtype, AD, work-cap, ownership or protocol predicate. The helper's behavior for zero contraction or empty output is a source inference until separately checked against actual fixed PyTorch.

`derive(old)` accepts a complete current-runtime function mapping and returns `(new_functions, replacements, proof)`. It guards the entire original constructor and Version helper, returns zero added functions and one replacement, and records all current direct dependencies plus the complete existing helper closure. This permits applying the same body fix after unrelated runtime increments without replacing their source.

The standalone CLI binds the exact actual3033 parent, checks all 3,033 SSA/block signatures, all native call arities and the complete call DAG, verifies the whole parent inverse and all 3,032 unchanged bodies, and emits source only. `build.py` derives the original complete paired cold builder with explicit scope labels and parent pins. All original compile/link/product/input checks remain unchanged.

No native, strict, or full-rewrite qualification is implied by this source package. The fixed92 reference and comparison predicates remain unchanged; a new image needs its own native94, pure94 and strict92 results.
