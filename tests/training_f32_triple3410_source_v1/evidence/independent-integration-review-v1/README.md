# Independent complete triple3410 delta review

Fixed commit: 013ce69ac70b66bb64f903695f51a8a7f37951b9.

All five complete source inputs were checked against the publication manifest. All 16 full-function derivations were replayed forward and backward, including every edit cardinality; all 19 delta bodies match the actual source producer's complete inverse. This independent review did not rerun the 11 MB parent composition or any native/Torch producer.

## Propagation and shared release

Both substantive branches of ranknf32triple_single_backward pass literal retain=1 to their complete previous backward paths. The root's original retain flag is consulted after pair propagation succeeds. The three new release functions are byte identical after explicit declaration and two recursive-call substitutions. Their matmul recursion decreases from depth three to two to one.

A release returns success immediately for a leaf (kind zero). A nonzero released flag at offset 328 is checked before parent traversal. Otherwise, it requires left release success, then right release success, before invoking the existing Saved release on itself. This guards a shared matmul node against repeated release once the existing Saved release boundary marks it released. The current original ranknf64prefix_release body is included here in full: it skips the release call on already released unary nodes but continues walking their left-parent chain. Its parent reads occur before the release call.

The complete current release_backward_saved_body was not present in the 157-function capture. Its final current identity and release effects remain a qualification dependency; the canonical800 body alone is not silently substituted for it.

## Opcode 58

The unchanged current ranknf64partial_apply dispatches a matmul to ranknf64partial_matmul. That complete body computes local contributions and deposits them into its parents. It does not invoke the new recursive triple backward routine. ranknf64partial_run retains the existing dependency checks: marked node, zero outstanding count, nonzero gradient, local apply, optional release, consumption and edge scheduling. Those full parent definitions are included with their exact source and body pins.

The four modified entry functions do not directly rewrite that scheduler. This establishes the local dispatch structure, not a new numeric PASS. Full entry selection, actual opcode 58 execution, all Owner checks and fixed-reference raw comparison remain required.

## Failure semantics

The new release family has no rollback path. If one child release succeeds and a later release fails, it returns failure without undoing prior release effects. Universal failure-time equality of every Owner byte is not promised by this source delta.

Separately, canonical800 partial_execute (20436 bytes, SHA256 11e3c5ef304443c63444ddccb6305b77607cea6c59ca7ca709932e7d79014fbb) writes the incremented header epoch at offset 24 in block b6 before partial_mark; immediate failure block b7 returns zero without restoring that epoch. dtype_original_backward_execute (16206 bytes, SHA256 c2949ca2e54ccab1720580e1117bdc01dc032be5ec95af1da41901a59d27dfad) similarly writes the epoch in b20 before mark_graph. The runtime reviewer independently reported matching complete actual double-image pins for those bodies. These observations require a source-proved distinction between early rejection and a path entering the old executor; they do not authorize changing expected values from observed outputs.

This review found no contradiction in the new literal-retain and depth-bounded release structure. Actual callee qualification, lifecycle and numerical execution remain required. No earlier double16 or retained96 qualification is transferred.
