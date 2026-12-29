# Complex32 high-rank leaf admission: complete HIA candidate

This increment implements native admission of plain complex32 leaves at ranks 5 through 64. The three complete functions and every reversible edit are included. It is a source candidate; it has not yet passed a new complete SOURCE, cold build or native observation.

The dense header reuses the complete extended geometry and private-hold blocks of `u1542_rankn_adview_geometry_valid`, while preserving the existing workspace, public/retired tensor row, storage, metadata, lifetime and reserved-field checks. Only dtype 13 extends beyond the existing four-rank domain. High-rank contiguous validation reads the actual rankN shape/stride arrays, checks every dimension and checks stride-product overflow. Extended geometry metadata is kept distinct from the inline shape fields when validating all descriptor words.

The strict complex32 leaf admits ranks through 64 and directs an existing high-rank gradient binding through `retainedlayout_binding_valid`. Its existing inline gradient path remains. The separate retained-layout complex32 candidate is required before claiming high-rank gradient support. No private tensor-row exception is added here.

`leaf_requires_grad` selects only high-rank dtype 13, validates the complete leaf with its current requires-grad value, then reuses the existing flag-change path. Other dtype routes remain in place.

Integration must bind all complete before-functions to the current 110-file parent, apply the aggregate and physical owner copies together, add the exact required imports, and preserve all 64 modules, fourteen limits, full SSA/CFG checks and 16 MiB image cap. The existing source-v5 complex32 and subsequent six-integer-cast fixes must be preserved. Two complete client rankN dtype tuples also require dtype 13 for tracked source creation; those are part of the later integration.

The earlier source-gate diagnostic demonstrated TypeError in the original clients and NativeError 7 after the tuple-only edit. This candidate addresses the native leaf side. Cast dispatch, gradient computation and the complete 98 original high-rank observations still require separate execution.
