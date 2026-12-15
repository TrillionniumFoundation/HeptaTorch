# Gradient-state successor to the preserved 2075 draft

This candidate keeps all numerical VJP operations, geometry checks, the original
217/Bool paths, and Owner transactions unchanged. Only `tad218_gradient_policy`
and `tad218_backward` change; the other 2,073 complete functions and their order
remain byte-identical. The complete inverse restores the first 2075 aggregate.

The independent locked-wheel probe42 completed successfully: 42 cases, 828
checkpoints, 2,874 snapshots and 48,858 fields were reported, with 126 backward
calls and no captured errors. Its original complete log/API and all42 summary
rows are sealed separately. Those log rows expose twelve selected fields; they
are not the complete seventeen-field observation records or installed-file
custody. Eighteen empty-first cases observed first/recreated Version2 and repeat3;
twenty-four nonempty-first cases observed first/recreated Version0 and repeat1.
All42 observed canonical gradient strides, including noncanonical singleton
strides on the original leaf. Original30 inputs and results remain unchanged.

The exact wheel commit d0f2af8b66b20da4baa50644c0cd3f887a2eae2e defines
`zeros_symint` in TensorFactories.cpp as an empty allocation followed by
`zero_()`. The pinned FunctionsManual.cpp empty-view branch returns this tensor.
Its exclusive Storage permits InputBuffer's subsequent in-place addition.
The new code therefore gives that first contributor one Version increment for
zero initialization and one for the merge. A nonempty final VJP is a view over
Storage, which fails the exclusive-storage predicate; its out-of-place merge
produces Version0. Descriptor UID ordering selects the first leaf-adjacent edge
under the pinned CPU ready-queue order; probe42 verifies its fixed depth/order
cells, not every conceivable autograd graph.

Policy codes are now: 0 invalid; 1 canonical Version0; 2 canonical Version2;
3 original leaf strides with Version1; 4 canonical Version1 for a standalone
direct empty view. That last direct-empty single-edge case is a source-derived
boundary, not a claim of independent Torch observation. The old30 empty-chain
cases have a nonempty final edge and do not close it.

Both Version bumps use the original checked `bump_version`; any failure still
reaches the original transaction failure path. Existing prior gradients retain
their own layout and Version and use the unchanged checked accumulation code.
No expected value, reference row, observer field or comparison is normalized.

The first 2075 draft's actual local cold build and original44 diagnosis are
preserved. Its 4,680 visible-field comparisons had zero differences but the
new42 empty-first observation exposed its Version1 defect. That earlier result
does not qualify this new candidate. This successor requires its own compiler,
native lifecycle/Owner/rollback execution, and full17 reference comparison.
No ELF identity is prefilled in this source package.

Candidate source is intended for
`tools/current_runtime/typed_view_chain218_v1/gradient_state2075_v2/`.
ROOT alone publishes repository references and starts CI workflows.
