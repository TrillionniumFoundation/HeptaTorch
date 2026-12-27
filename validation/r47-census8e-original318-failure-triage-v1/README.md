# Current census image: original318 failure triage

These are complete, unchanged outputs of the two original318 executions on image `8e130adf6a803ce514b9eaaf877ad19195cdee6ce100ca6fd10f5ef3d33b37ee`, built from the published `0d7b2fdb…` typed-half AccumulateGrad census source. They do not describe the earlier `d41fb828…` image.

Both roles completed four observations: cases 396, 397, 398 and 399. Cases 396, 398 and 399 match the original comparator completely. Case 397 completes its three backward operations and cleanup, but retains twelve mismatches: `AsStridedBackward0._saved_size`, `_saved_storage_offset` and `_saved_stride` return native status7 instead of `[6]`, `0` and `[2]`, at the initial graph observation and each of three subsequent observations. All other original compared fields, including the gradient bytes and versions, match.

Both runs then terminate with native status9 in the original `release_since(mark)` call. The separate original checkpoint/wire diagnosis identifies case400, after its third backward, as the failing cleanup. It is a Float16 `[2,3]` permutation `[1,0]` converted to Float32 with copy and preserve-format. Full actual process, checkpoint and wire records are being retained in their own package; this triage directory contains the two whole reports and the common, byte-identical observation and difference files, not a substitute for that archive.

`ROOT_REVIEW.json` records exact identities, count interpretation and every field difference. The `.original.json` files preserve original bytes. Both client reports pin the same `OBSERVATIONS.original.json` and `DIFFERENCES.original.json` contents; their original physical paths remain unchanged inside the reports.

This new image has not passed the complete318 gate or original Owner replay. The dedicated16/3043 executions remain held while the saved-property and case400 release failures are repaired. No old native result, full SOURCE admission, default-runtime promotion or PyTorch-wide completion is claimed.
