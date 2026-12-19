# Fixed original840 relationship reader correction

The second actual host attempt g24:21 stopped after 62 captured callbacks and before any of the 840 original application-file callbacks. All 62 captured values have been stored with complete readback; their transport scope remains partial.

The original Python producer creates actual-full-report-links.json without a status key on its successful relationship-summary path. It writes the prepare result with summary.get("status", "COMPLETE_ORIGINAL_REPORT_RELATIONSHIPS_ONLY"). The original JS receiver used links.status directly in its equality assertion and return value. The actual prepare value was the documented default; the JS value was undefined.

The only receiver edits use own-key presence to mirror that original producer expression and return the same verified value. No original JSON report is changed. Present UNKNOWN, failure, null, false, zero and empty-string values remain present values; the correction does not promote them or remove any failure condition. The complete original producer and both actual JSON documents are in the source derivation.

The executor changes only its output/session namespace from host-v2 to host-v3. The actual entry, BOM-fixed support, stored-file reader, profile, source bundle, original logs and all limits remain byte-identical. The execution input and source lock carry the new receiver identity and namespace. Both failed attempt guards and all failure evidence remain intact.

## Review

Read replay-inputs.json and replay.js, then call replayMain3870OriginalRelationshipFix(ready, readBlobRawString, U, Git). The replay loads complete immutable sources and captured report bodies, derives the nine source files, checks full before/after reverses and compares the complete generated report and output files. It does not call the actual receiver or any decoder.

## Actual execution boundary

No third actual host attempt is authorized by this source package. A separate Root review, publication and explicit GO are required. After that authorization, the unchanged executeMain3870Original840Reviewed entry and underlying ROOT_REVIEWED_FIXED840_SINGLE_RECEIVE_V1 token apply in the new host-v3 namespace. The existing durable START/readback, synchronous callback capture, whole-result-before-remote-IO ordering, 45-second unknown-IO stop and persist-captured-only continuation rules remain unchanged. Unknown writes are resolved only by read-only expected-SHA lookup.

The receiving CI's original window2 finalization failure remains a failure. This package grants no numeric qualification, no original native or Torch rerun and no completed receipt of the 840 originals.

## Preserved actual evidence

- First receiver failure: a1e023f9737e4b5091858a75251a7fc39a2101de (original BOM census).
- Second receiver failure: 19016fa846e07edc351e2eb52f1c1df1d8b7a280 (relationship state shape).
- All62 callback storage Ready: 61e4c3f42e4b817c7ee6cf2edc5108226e1e1d99; full publication roster: 7248992b919818d1fa42736057494b2f1e017dd8.
- Complete callback storage index: fc44d9af3da687a59e379c7119a701ee5d441fe1. It binds 83 pieces and 62 indexes to complete captured values, without a new decoder call.
- Readback failure/recovery record: 063a0e45f222c7d8cd9e777cff03e44d287f57f3. The write had returned its expected SHA; one exact read-only API fetch recovered the complete matching body, with no create retry.
