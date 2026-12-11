# Retained intermediate gradients: independent bb89 / 1271 evidence

This standalone successor of caff1270 admits the existing retained-intermediate role and executes the original retained hook before the same node's Saved check. It changes only native_targeted_grad_cone and native_targeted_grad_execute and adds native_targeted_grad_retained_apply. All other 1,268 complete functions, the independent owners step, the compiler and original cleanup bodies are unchanged.

The wrapper records a prefix effect only after original retained_apply succeeds, the actual new gradient binding equals the reservation, and that binding differs from the old binding. The original caff single-request retain=False Saved6/10 commit boundary remains in force. This does not establish retain=True Saved-error retained-hook poststate semantics, arbitrary-error commits, new resource guarantees, or a complete autograd contract.

The original 250 cases and 1,000 rounds remain unchanged. The full HIA entry model records 765 numerical matches, 235 matching original exceptions and zero unsupported rounds. Its real native image is independently built from bb89: 25 original physical compiler units, original link and stack inspection, all newly compiled objects compared byte-for-byte with this same candidate's prior compiler objects. There is one successful cold build; no parent native result, two-cold or whole800 qualification is transferred.

The native replay covers all 13,084 frames: 8,834 frozen model frames plus 4,250 original public initialization frames. Every complete response and before/committed Owner byte string matches the fixed V11 records. All 250 actual processes exit zero. There are 245 error-response frames, including 221 complete Owner rollbacks and 24 semantic-error commits. The 235 reference-exception rounds are a different denominator: the remaining ten error frames are original auxiliary observations.

Torch comparisons preserve the original observed logical metadata, words and object/Storage alias predicates. The original fields is_view, base_is_none, is_leaf, storage_bytes and physical_hex remain unobserved by this model. Full native-versus-model Owner equality does not add those Torch observations.

The archive contains every original file under this layer's draft directory, its explicitly listed programs, the complete unchanged fixed250 reference and the independent static review. Complete model request/response/trial/committed Owner records and complete native transcripts/Owner archives are retained. Parent caff execution directories are not recursively repackaged. The complete member catalog is the first archive member; each restored path is an independent regular single-link file with exact original bytes and mode. SHA256, Git blob SHA1, archive member census and the whole-original roundtrip are checked.

Historical failures remain: the first source Python-version guard, an unobserved/fenced model-source launch, the preflight textual-locator error, and the first cold controller's nonexistent partition-copy admission path. The last failed before any compiler or linker. Its successor binds the actual original partition input recorded in the immutable source inventory. No frozen HIA or reference was edited to remove a failure.

Companion parent source: tools/current_runtime/targeted_grad_saved_exception1270_v1. Companion parent evidence: evidence/targeted-grad-saved-exception1270-code-native-20261211. This package does not itself assert that either companion is already committed.

Restore with:
```
python3 restore.py --index archive-index.json --archive-directory archive --output /new/absolute/directory --report /new/absolute/restore-report.json
```
