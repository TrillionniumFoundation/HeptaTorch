# Complete old17 reception with a separate window-4 origin

This host composes two real receiving origins. It preserves the entire original v2 host, codec, source admission, per-part durable write/readback, file SHA/EOF checks and original semantic reviewer. Its new APIs append a separately admitted window-4 path; the old same-run receiveAll and finish APIs retain their original checks and cannot accept the failed original window.

The original receiving origin is fixed to run 50358303128, attempt 1, head 8fafa9b245784c34829e4a192eb52e045af1c456. Its complete run, seven jobs, seven artifacts and original failed window-4 log are embedded in the fixed producer evidence. The run stays FAILURE, job 155408541971 stays FAILURE, the actual receiver remains SKIPPED, and no original window-4 artifact is invented. Preparation and windows 0,1,2,3,5 must retain their actual successful jobs and complete artifact metadata.

The separate origin must be a different completed first-attempt run of .github/workflows/hia-native17-window4-recovery.yml at the explicitly supplied published head. Its sole declared job, every declared/post/terminal step and sole retained artifact must be successful and independently bound to that run and commit. A failed, queued, incomplete, reused-original or missing origin cannot yield a completed receipt.

## Loading

load.js exports an async loader. Supply a complete text reader with signature read(path, expectedIdentity, immutableLocator) and a trusted identity function supporting strings and Uint8Array. The loader reads every pinned input in full, verifies both the whole host and its complete old-source inverses, admits all original sources, and then admits the recovery sources. It returns the receiver and the two opaque admission capabilities. No fixture profiles or source overrides are accepted. All old generic controls remain unchanged and are not automatically re-executed.

The dependency manifest supplies exact Git blob locators, including the old sources whose current repository paths may have changed. The original semantic reviewer is a byte-identical copied input, not a replacement predicate.

## Complete reception

Call receiveAllWithRecovery(recoveryAdmitted, args) once after both complete terminal metadata sets are available. The arguments are:

- expected_recovery_run and expected_recovery_head: the real separately published recovery origin.
- preparation: complete original preparation log, original terminal run/jobs/artifacts text, and expected_head equal to the fixed original receiving head.
- load_window(index): complete original log and complete original terminal metadata, called only for 0,1,2,3,5.
- load_recovery_window(): complete new window-4 log, new complete terminal metadata under complete_official, and original complete terminal metadata under complete_original_official.
- persist_part(payload): the original durable writer contract. Store the full provided envelope as a Git blob and return its blob plus complete_readback_text. Every received part is independently decoded and hashed again after that readback before advancing.
- final_metadata(): return complete_original_official and complete_recovery_official as raw three-resource maps. Both are checked before receiving any windows and again after all selected bytes are durable.
- optional on_preparation/on_window callbacks: retain each complete returned report and original decoded proof text.

The 235 original files and 317 parts stay in the original complete index order: 0,1,2,3, then the separate window 4, then original window 5. The immutable index must be identical in every window. All existing binary record shape, stream role, order, bounded proof part, encoded extent, ZIP roster, original file byte range, remote readback and whole-file SHA/EOF checks remain intact.

The complete transport receipt records all seven original receiving jobs plus the one separate recovery job. It contains the original failed run/job/log and the full separate origin explicitly. Its transport-only PASS does not rename either run, change an official conclusion or reclassify the underlying native application failure.

After reception, use the unchanged reviewOriginalReports function with the original contract text, complete transport receipt and a full-byte loader that reconstructs each file from its durable envelopes. This independently checks the original reports and wire records. The original case-15 expected 7 / actual 9 remains a failure; no qualifier or native code is re-executed.

## Scope

Only source admission and the existing actual failed-origin metadata have been exercised while building this package. No new window payload or successful recovery origin has been received yet. The complete original 692 MB native artifact is not downloaded again. All original 1 MiB part/proof, 4 MiB encoded-window, 384-member, 192 MiB raw and 16-window limits remain unchanged. The host does not bypass a real total-window excess.

This package performs no Python, compiler, native, Torch or HIA VM execution. Current source checks are not an actual recovery success. Missing future data remains pending; public qualification remains HOLD.
