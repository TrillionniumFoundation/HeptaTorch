# Native Mish F32 proposal

This candidate extends the exact 1,027-function source `43ac7a862950364431fa48dac5147676fdb6288b46a213d805499672dc45b5e4`. It adds command 3 / selector 65553 and graph operation 74. The separate Softsign, Tanhshrink and LogSigmoid candidates are not silently included and their numerical qualifications are not transferred.

The fixed parent already implements Hardshrink (graph 67 / selector 65546) and Softshrink (graph 68 / selector 65547), including the lambda parameter. The audit directory records the existing complete function bodies and source census, so this work adds the missing Mish operation instead.

Forward and first-order backward execute wholly in HIA. The candidate reuses native scalar/vector exp and log1p primitives and adds a small-argument tanh helper. Mish saves the exact input, produces one owned gradient contribution, permits output mutation, and rejects a changed saved input Version. No Python, Torch or host numerical callback runs inside the native kernel.

The strict reference-only probe covers 3,100 numerical/seed observations, eight geometries and 24 mutation observations. It passed the original eleven provenance checks and all 12,567 installed wheel member checks before and after. Earlier reference attempts are retained outside the candidate: one omitted the required AVX2/single-thread environment; one encountered the expected prohibition on mutating an overlapping view. Neither attempt is a native result.

The proposed qualification freezes 2,632 forward/no-grad cases with 1,320 first backwards, 26 lifecycle/dtype cases, real address-space exhaustion and recovery, complete physical Owner rollback, and independent pure replay of all predicates. The pure reader imports neither Torch nor the native executable. Tolerances are fixed at relative 2e-6 plus absolute 2e-7, with exact metadata, NaN classification, infinity sign and bidirectional zero/sign classification.

This source proposal and reference probe do not establish a native numerical PASS, a full Mish API implementation, or a complete PyTorch rewrite. The added public ABI is bounded to out-of-place F32 and first-order autograd. F64, Half, BF16, integer, Boolean, in-place and higher-order APIs require their own explicit work.
