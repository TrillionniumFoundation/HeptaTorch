# Owned Adam scalar/tail lerp refinement

The actual fixed Torch 2.15.0 CPU reference and native 3424 comparison executed all original 16 cases and 187 snapshots. Fourteen cases passed. Two signed-zero discrepancies remain in exp_avg: index 0 of the length-1 case and index 32 of the length-33 case. Native produced 0x80000000 where the fixed reference produced 0. The original failed comparison remains evidence; no tolerances or original cases are changed.

Ordinary Adam and AMSGrad call the same lerpf helper. This refinement updates the two owned optimizer call sites and adds three actual HIA functions. The generic lerpf and all other 3422 original functions remain byte-identical. With a unit weight, scalar/tail lanes use the negative of (1 - weight); AVX2 full 16-element inner prefixes retain the original vector coefficient (weight - 1). All non-unit weights retain the exact original result. The helper determines the common coalesced inner span from the actual exp_avg and gradient descriptors, including transpose and broadcast layouts.

## Provenance and current qualification

Parent source: 11182522 bytes, SHA256 2346dc3e40eb6950d04635d062d047082b1754cf11ff9a6b8619bbf4273486b2.
Refined source: 11188689 bytes, SHA256 e3727544e7035d1ef4966da56a7b646eb84a2a1edf90f6508436c2ceea2ec6cf, 3427 functions.

The original source checker verified every added/changed function, the complete parent byte inverse, and all unchanged original function bodies. The retained source job exited 0 with complete streams. Native and numeric qualification remain PENDING in this source-only checkpoint. The paired builder uses the unchanged original eight pinned builder files, compiler, linker, supervisor, product population and limits. No global PyTorch coverage claim is made.

## Separately preregistered extended controls

The fixed_reference directory defines 68 cases and 408 snapshots: Adam and AdamW, ordinary and AMSGrad, scalar/empty/contiguous/transposed layouts, sizes around the AVX2 16-element boundary, beta1/beta2 zero and standard nonbinary beta controls, and repeated None/negative-zero/positive-zero gradients. The collector seeds the leaf through autograd.backward to match the native seed operation and records the actual resulting gradient as an additional observation. The original 16-case collector and matrix are unchanged.

The exact comparison policy remains absolute 1e-6 plus relative 1e-5, NaN-category equality, and exact signed zero. The extended source manifest is fixed before execution. Its coordinator preserves the original environment, interpreter lookup, exclusive lock, unchanged eleven predicates and complete custody before/after checks. Neither proposed reference traces nor proposed comparison results are represented as executed here.
