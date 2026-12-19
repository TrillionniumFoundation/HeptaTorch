# Bool3435 public25: original actual reference failure

Run 50411623228, attempt 1, at commit 3ae87b3da2f15b868b42129f029454540bf30716 completed with failure. The original fixed Torch reference ran and failed at the first `bool-input-before` observation. The two native application trajectories were not launched. The independent dual-cold build step had completed successfully; that is separate from application qualification.

The exact original assertion compares shape, strides, storage offset, physical bytes and logical bytes. The complete job log identifies the failing capture, but does not contain those actual field values. The source-level Bool-copy hypothesis is therefore not recorded as an observed byte difference. The original fixture, raw noncanonical Bool bytes, all 14 comparison fields, HIA and expected statuses are unchanged.

The original reference emitted its FAIL summary after assigning `complete_or_partial_publication_lifecycle` and writing `application/reference/report.json`. The entire partial constructors and observation are saved by that original code path. They still require receipt from the archived original report. No qualification report was produced by this controller path: execution stopped before the native, pure and qualification stages.

## Complete official evidence

The four raw files preserve the complete official run, jobs, artifacts and decoded UTF-8 job log. `official-receipt-index.json` records their full byte counts and SHA-256 identities. The log was fetched once after job 155539228339 completed. Nothing was replayed or dispatched to obtain this evidence.

The official application artifact is 17281948887, `hia-bool3435-not25-50411623228-1`, 689,751,208 bytes, SHA-256 597052b3ee6e5ceaa5d17a66a1347b48b57ada9dc9f4d77c65fc0932b0d58d3b. It contains the original `evidence.tar.xz`, manifest, checksums and archive readback. Its payload has not yet been received by this review.

The official build artifact is 17281746169, `hia-bool3435-native-50411623228-1`, 134,217,038 bytes, SHA-256 3d70b17be2ac7c7f15332ca274192ecf9ff2dbdc345fbc1eb63b94a00aa0b0f2. Its payload has not been received by this review either.

## Read-only review

`official-failure-review.js` was executed against all four complete raw inputs plus the fixed original reference and adapter. Its complete result and replay capsule are retained. The program verifies official identity, terminal state, step outcomes, both artifact identities, actual reference/controller summaries and the full original traceback. It establishes that the failure preceded `torch.bitwise_not` and that the printed summary followed the original partial-report write. It does not infer the missing tensor fields, execute Torch/native/Python/HIA, or change the original failure into success.
