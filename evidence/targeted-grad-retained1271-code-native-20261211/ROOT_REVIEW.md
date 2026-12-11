# Root review: targeted retained intermediate gradients, exact bb89 candidate

## Implementation and bounded result

This increment publishes 25 complete production files for source `bb89b53f8ab6352a616a95e233c4c634f4368143cde8c56c736f314e4ba3069c`, 1,271 functions. It changes native_targeted_grad_cone and native_targeted_grad_execute and adds native_targeted_grad_retained_apply. The other 1,268 complete functions and independent Owner/step support remain byte-identical to caff1270, whose source and evidence are published in commit 014bb92ac479a2dc6614ece9238e249b4aefd423.

The real retained hook runs before the node's Saved check. A prefix effect is recorded only after the retained operation succeeds and the actual new gradient binding equals its reservation and differs from the old binding. The original single-request retain=False Saved6/10 commit boundary and cleanup predicates remain. Wire93 retain_grad differs from autograd retain_graph.

The unchanged 250 cases / 1,000 rounds produce 765 numerical matches, 235 matching reference exceptions and zero unsupported rounds. The model records 8,834 frames and 24 semantic-error commits. The original fields is_view, base_is_none, is_leaf, storage_bytes and physical_hex remain unobserved in this fixed test; later evidence is not used to backfill them.

## Actual source, compiler and native verification

Root checked original H authority for source a35f (7,039 stdout bytes), compiler a4c5 (2,783), model a48c (3,175), cold a5b1 (775) and native a5e0 (4,116). All five actually succeeded with exit 0, full durable stdout and empty stderr.

All 25 original physical units compiled under unchanged limits. A separate cold build compiled fresh objects, compared all whole objects to this same candidate's compiler outputs, and passed original stack/link checks. Its 5,566,464-byte native image is SHA256 `144ef2cffa6b3b4dfcafd49bf99c012477cb1332a48ed44defcd873553a6a3ed`. This is one successful cold build, without full800/two-cold qualification transfer.

All 250 real native processes exited zero. The replay executed 13,084 frames: 8,834 fixed model frames plus 4,250 original public initialization frames. Every complete response and before/committed Owner byte string matched the model. Its 245 error-response frames comprise 221 whole Owner rollbacks and 24 semantic-error commits. The 235 reference-exception rounds use a different denominator; ten error frames are auxiliary observations. Native Owner equality adds no unobserved Torch fields and does not observe the internal native trial state.

## Known retainTrue failure, included with actual authority

A separate new 60-case / 160-call domain completed 2,620 original bb89 native frames and found retained-gradient poststate differences in 29 cases, totaling 224 field differences. The complete baseline report, SHA256 `3ab2bf13e19330f032737e5cbf6812e281c06b2a19a48670874422b4731d3ed4`, and original H authority, SHA256 `e17456c37489fa7861fd07b8a6ff465313940d3c010bdd615bb3caeee60998b8`, are included. Its status is COMPLETED_ACTUAL_BASELINE_WITH_DIFFERENCES. The diagnostic process exiting zero is not a semantic pass.

These new failures are outside the frozen250 domain and remain an active HIA repair. This source does not provide complete retain=True Saved-error poststate semantics, arbitrary-error commits, new resource guarantees or a full autograd contract.

## Complete archive and publication scope

Root checked all original 59 payload leaves: 56 complete inline files (1,449,115 bytes) plus three actual uploaded archive blobs, verifying all modes, SHA256 and Git identities. The complete archive is 20,501,604 bytes, SHA256 `704166580a4eae448ba98ef01166067a7c989f23f5d5f81dbf26a80c3ce1ad8f`.

All 69,200 originals / 386,982,424 bytes, represented by 6,304 content objects, were restored and compared byte for byte and mode for mode. This includes this layer's full source draft, all model/native transcripts and Owner bytes, the fixed250 reference, programs, complete inverses and independent review. Parent caff execution directories are not recursively repackaged; they remain an explicit published dependency. Historical guard, locator and pre-compiler path failures remain preserved.

Default800 is unchanged; no parent native qualification transfers. Full PyTorch completion remains 0 / 2,590 native declarations, 0 / 688 derivatives and 0 / 17 system contracts. Internal HIA function counts are not completed public API counts.
