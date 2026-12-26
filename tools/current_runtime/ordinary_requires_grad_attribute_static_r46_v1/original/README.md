# requires_grad attribute: isolated client-only candidate

This desktop preparation adds the missing attribute setter and deleter. It calls the existing metadata(), is_leaf and requires_grad_() APIs, retaining native command 90 and the original view refresh and synchronization. There is no new HIA operation or Python requires-grad cache.

Attribute assignment rejects both True and False for a nonleaf, while the original method keeps its nonleaf True no-op. Strict bool checking, deletion and nondifferentiable-dtype failure texts come from the pinned upstream C++ implementation. Positive scope is ordinary rank0..4 F32; nondifferentiable False retains the existing native path. F64, complex and high-rank assignment are not enabled.

The same single insertion is independently applied to the current-main client and the larger frozen4410 client. They remain separate before/after pairs. main-client/after.py must not be replaced by the larger frozen4410 version. Only one external client member changes; all82 source identities and the other13 client identities stay exactly as recorded in the original complete index.

Because ai395 is unreachable, desktop receives the previously verified complete changed-client bytes and source index; it does not reread all96 original files or materialize the other13 client members. client-fragment contains the one changed member only. The future real regression requires a complete matching14-client root and exact actual native image SHA256. All actual inputs remain null.

The static verifier checks complete AST preservation, unchanged old methods, exact one-insertion byte inverses in both contexts and fixed upstream error ordering. The original four upstream methods are preserved whole with decorators, but are not executed or counted. The13 finite native regression cases are prepared, not passed: leaf True/False/True, both nonleaf property values, original method True/False behavior, five non-bool values, deletion and integer dtype True/False. No source admission, compiler, cold build, Torch, native numerical operation, or graph/GC qualification is executed here. No old ai395 terminal status is reused as desktop evidence.
