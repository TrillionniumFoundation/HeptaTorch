# Computed F64 gradient through clone

Source proposal for the complete shared3128 image. The exact current linear backward body is an admission precondition; its historical basis is not treated as proof that the current body matches. Full original source validation and new double cold builds are required before execution.

The linear traversal carries a computed-VJP flag. It starts at zero, becomes one only after a successful non-clone VJP and passes unchanged through clone. A clone with computed incoming gradient makes a fresh full copy through the existing no-seed-bump allocator. Other steps, including clone-only gradients originating from the explicit seed, use the complete existing f64ad_step. The old full predecessor remains as an added alias. No SGD arithmetic, seed function, gradient accumulation, validator, saved-state or release predicate is modified.

This addresses the observed dense clone-prefix leaf-gradient Version differences in the new mixed48 cohort. It does not claim those failures are fixed until the same strict48 and original32 run on the new image. The tanh differences are a separate open issue. The complete mixed48 native failure and first pure-reader failure remain retained.
