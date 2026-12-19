# Candidate correction for Adam parameter scalar order

The immutable public16 comparison failed on 72 F32 words. The two complete HIA parameter element bodies currently compute lr*(exp_avg/bias1)/denom. The fixed Torch source first computes its scalar lr/bias1, converts it to F32 in the CPU addcdiv kernel, and evaluates parameter + scalar*exp_avg/denom. The candidate changes only this tail in owned_adam_element and owned_amsgrad_element4.

The complete original3700 source was read under its11900763/e9f1ce5f pin. The focused nine-file patch passes two whole-function inverse checks and four actual rejection controls. An independent Python float32 replay of all480 saved-reference-state updates is exact; all8 first actual native divergences are reproduced by the old tail. The12 old-tail discrepancies here use reference states at each update and do not replace the original72 full-trajectory differences.

All16 original cases have exactly representable F32 bias corrections. The current powuf algorithm is intentionally preserved; this packet does not prove Python-double bias parity for other domains. Complete successor source ancestry/partition admission, original-budget paired cold builds, and actual public16 zero-tolerance comparison remain required. The existing3700 image and every fixed reference remain immutable.

The complete primary sources are vendored under evidence/patch-diagnosis-v1/upstream with their original LICENSE. Their origin is pytorch/pytorch@d0f2af8b66b20da4baa50644c0cd3f887a2eae2e. The whole adam.py SHA equals the original official-wheel member recorded by6e11. No Torch process is executed by the diagnostic.
