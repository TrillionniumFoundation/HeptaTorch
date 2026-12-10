# CELU SavedTensor lifecycle and allocation recovery supplement

This independent package adds 86 lifecycle roles and four real allocation-refusal
roles. It leaves the existing CELU 1,612-case matrix and its original source,
reference observations, parameter phases and raw-word comparisons unchanged.

The two alpha encodings are `0x3ff0000000000000` (1.0) and
`0x3fe0000000000000` (0.5). Each repeats all 43 original GELU lifecycle roles:
five view layouts, all eight release, Version, rollback and backward modes,
and three direct-leaf repeated-backward roles. The input is explicitly changed
to F32 -0.5 to exercise CELU's nonlinear branch. This is a new fixture, not a
reclassification of the existing CELU or GELU observations.

The preserved checks cover saved input layout and Version, old-graph refusal
after input mutation, re-forwarding the same view, unsaved output mutation,
both early-release orders, first gradient aliases across repeat backward,
default SavedTensor freeing, duplicate-release atomic rejection, stale handles,
all logical and physical words, complete metadata and full Owner rollback.
Every lifecycle and resource recovery ends with the original live-count and
Owner checks. Numeric comparisons are exact F32 words without tolerance.

The forward resource role requires at least one real successful native
allocation followed by status 3 and whole-Owner rollback. The backward resource
role requires the actual backward packet to return status 3 with complete
rollback. Both restore the original OS address-space limit and recover using
the same input view; backward recovery uses the same original graph and seed.
Two alpha values produce four separately recorded native resource processes.

`reference_only.py` first captures all frozen source inputs, all complete byte
inverses and the unchanged old CELU matrix source contract. It then observes the
86 lifetimes and four recovery references using the original exact locked
PyTorch wheel, AVX2 backend and one thread under the existing paired oracle
lock. This step performs no native execution and cannot prove real OOM behavior.
The actual native producer and complete pure replay must use the same final
candidate after its two independent cold builds and complete source-to-800
admission. No candidate's prior result is transferred.

`framework-derivation.json` contains both complete source identities and every
changed byte span. `framework_controls.py` reconstructs the entire original
GELU files in both directions, checks their published repository identities,
and proves the four numeric/physical helper functions are unchanged. The old
templates are retained under `templates/`.

This addition does not claim coverage of every alpha domain or a complete
PyTorch rewrite. The original 1,612-case CELU gate continues to cover its
separate raw64, signed NaN, conversion, reciprocal overflow and priority cases.
