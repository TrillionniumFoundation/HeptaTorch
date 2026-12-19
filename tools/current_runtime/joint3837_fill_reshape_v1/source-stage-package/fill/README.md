# F32 leaf fill with live Saved consumers

This component extends one private fill-admission function in the complete, fixed 3836-function parent. It adds one private metadata validator. The Scalar opcode 204 parser, the no-grad decision, all element writes, the single Version increment, every Saved constructor and backward version check remain byte-identical.

The new domain is an F32 leaf of rank 0 through 4, requires_grad true, with a valid original descriptor, the complete original gradient binding, an exact full incoming-edge census, no retained child views, and the original scratch restrictions. A genuine leaf view must have flags 3 and a validated earlier, untracked F32 root sharing the original Storage and Version. The private validator derives from the complete original view metadata validator; it retains generation and current-version checks. This is not a general nonleaf mutation extension.

The ordinary operation is `torch.no_grad(): x.fill_(1.25)` while an output such as `x*x` retains both parent edges and Saved values. Mutation must happen, increment the existing shared Version exactly once, and leave those Saved values for the existing backward mismatch error. An early format refusal is not equivalent.

The old leaf-state validator excludes a nonzero field 208. The complete node_retain body updates field 208; field 88 is a separate ownership counter. The new incoming census counts both graph-parent slots, including the same parent twice. No claim relies on treating field 88 as the gradient-edge count.

`source_check.py` performs two whole-function inverses (2 and 5 exact edits), uses the original complete parser and call-ABI checker, checks all direct callee bodies, partitions the selector inputs, and reruns seven rejecting mutations, including a nonzero original grad-function field. Its opaque original-validator returns are source-level selector partitions; they do not constitute a physical Owner proof. `graft.py` accepts only the complete pinned parent, verifies every direct callee again, changes exactly one function, adds exactly one helper, and reverses the entire resulting source byte for byte.

The fixed 84-case reference and comparator are unchanged. The old run's six F32 Saved-fill refusals, 18 missing snapshots, and all 282 comparison differences remain recorded. Whole-source, original capacity, paired native, and actual 84-case qualification remain pending until separately executed. Original35 and the private eight-table Owner gate remain open.
