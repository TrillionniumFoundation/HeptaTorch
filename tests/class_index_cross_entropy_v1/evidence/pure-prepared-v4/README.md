# Complete deterministic CE physical replay V4

This successor binds only the actual successful deterministic native job 1a28935d9ef-774e-5567 and its full 53-file source population. Its driver differs from the original V4 driver at exactly three direct watched-set iterations, each replaced with sorted(watched), with the complete old driver and forward/inverse preserved.

The original 7,995-byte physical replay, 5,264-byte fourteen-field comparator, 10,564-byte worker, fixed-reference reader, 30-item reference lock, 7,709-byte resource sampler and 9,586-byte process supervisor are unchanged. The new native reader is a complete three-edit derivation from V2; the source gate is a complete four-edit derivation from V2 and preserves the original 9 source, 8 audit and 3 fixed-provenance controls, adding 4 inverse-source corruption controls. The outer bootstrap adds one check and preserves every original resource/process budget.

Local source preflight passed. The frozen request has not yet run at publication time. This package grants no numerical qualification. The historical V3 recorded-order replay experiment is preserved separately and is not consumed by this successor. Full 203 cases, 12 rollback cases, 2,667 snapshots, 387 backward cycles and 37,338 exact original field comparisons remain required.
