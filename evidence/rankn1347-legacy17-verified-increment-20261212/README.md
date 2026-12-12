# Rank-N legacy public-entry compatibility: verified increment

The exact 1,347-function source `b89a3cc39b88e5575c55b318c643ed599760b25d875026b6c1406918b0e8bc94` and native image `5817ac86683f533180ee74daccb62ed74a3cd3e5ff51adae099ef57db4a50260` passed the preserved 17-family public-entry compatibility gate.

## Actual qualification

Native job `1a269137b7d-10ced-cfcf` completed with exit 0. It exercised all 17 frozen interface families, 40 extended input fixtures, 112 expected interface refusals, 86 legal positive checks, 41 stale-handle checks, and 234 complete Owner audits. Both native children exited cleanly after 1,086 complete transport frames.

Pure readback job `1a26918e772-10ced-d052` completed with exit 0. It replayed all 1,086 saved request/response frames and 243 complete Owner objects (169,163,808 raw bytes) through the original predicates without launching a native child. Original fixed reference custody remained bound to the same wheel and source records.

The native and pure reports and their actual process authorities are included under `original-small-results/`. Earlier source and native failures are retained unchanged. The final production entry point is `tools/current_runtime/tensor_rankn_geometry_legacy_qualification_v9/`; earlier source versions remain present because the final verifier checks complete inverses against those exact originals.

## Delivery boundary

This increment publishes all 129 source files in the complete qualification history and its available small result/authority records. The full 7,854-member lossless source/native/pure archive, including every raw frame and Owner object, is still being transferred separately. This commit does not claim that the large archive has already been published.

These results qualify this finite legacy compatibility gate on the stated 1,347-function image. They do not transfer to the new 1,409-function image or close any full PyTorch schema, derivative, autograd, device, resource/OOM, or system acceptance item. Canonical selection remains unchanged.
