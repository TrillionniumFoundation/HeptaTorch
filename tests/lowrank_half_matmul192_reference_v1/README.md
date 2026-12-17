# Actual fixed Torch Half/BFloat16 matmul leaf AD reference192

This is a new numerical reference collector. It runs the original eleven provenance checks in the same actual fixed Torch process, between the complete original 17467-file/12567-member custody checks and under the existing exclusive prefix lock. The original108 clone reference remains byte-for-byte as the explicit derivation basis and retains its separate qualification.

The 192 ordinary cases cover15 explicit rank1..4 geometries, both dtypes, left/right/both requires-grad, optional retained output, plus three shared-input families. Three distinct literal seeds exercise accumulation, clear-after-second-backward, final retain_graph=False, held old gradients and explicit public release. Negative zero input literals remain negative zero in JSON. No numerical answers are computed by this producer or its pure reader; actual Torch tensor bytes and identity/layout/version metadata are recorded in full.

The normal HIA matmul AD implementation is a separate successor. This source-only package does not qualify native HIA or transfer earlier reference qualification. Use the explicit launch materializer; its complete manifest is checked before any actual child.
