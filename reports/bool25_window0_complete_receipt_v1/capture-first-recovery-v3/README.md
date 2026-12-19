# Bool0 capture-first host recovery V3

This is a storage-harness recovery for the original Bool0 window-0 receipt. The exact original entry a96d5ca05e413a260d8ca77dcd5300659b22a9d0, all original dependencies, profile, attempt-1 packet, ZIP bytes and archive limits are unchanged.

## Preserved previous failure

The published V2 cell ended with ROOT_CALLBACK_OR_FINAL_STORAGE_FAILURE after a 45-second timeout while saving complete-host-result.json. Its final raw entry result had not first been captured, so its PASS or FAIL value is unknown. Reaching that save call is not proof that all 209 members passed: the original entry catches internal exceptions and returns a full failure result too.

The complete original error, input list, last durable 125-member checkpoint and progress through ordinal 139 are preserved. The 125 checkpoint covers 44,200,196 original bytes and 47 complete small UTF8 copies / 416,542 bytes. Those counts do not replace the intended 209-member / 225,830,476-byte admission.

## Exact change

Twelve explicit edits derive the new harness from the complete published V2 harness, with complete forward and positional inverse records.

Before the unmodified entry runs, the harness whole-reads and SHA-verifies the checkpoint's 76 ordered source/payload rows, representing 73 unique blobs and 42,606,827 counted bytes. The entry then receives these exact original strings from the cache.

During decoding, every original event and every complete member callback record is captured in synchronous session storage. No Git IO takes place in onMember or onEvent. The original small-text policy is retained: at most 131,072 bytes per complete UTF8 member and 8 MiB in total. Those strings are captured in memory, without remote writes. The first 125 new member records must equal the complete old durable records.

Immediately after the original entry returns, its entire object is captured before status handling, result serialization or remote persistence. Complete callback metadata and the full decoded capture are stored next. The same handling preserves an original FAIL result.

Only then are documents persisted: the complete result first, callback metadata second, optional small original texts next, and a final storage receipt last. UTF8 parts are at most 675,000 bytes, preserve codepoint boundaries, and carry full whole-document identity, ordered offsets, per-part hashes and complete readback receipts.

Before every create call, the complete raw part and expected Git SHA1 are captured. The returned SHA is captured before its full readback. A timeout stops the operation without retrying create. A separately authorized read of the expected SHA can resolve an unknown write without replaying the archive.

## Execution

The complete driver exposes:

    executeBool0CaptureFirstRecovery(ready, io, memory, progress)

- io.read(sha) returns the complete immutable raw string.
- io.create(raw) creates a UTF8 Git blob and returns its SHA.
- memory.set/get provide synchronous session store/load.
- progress is synchronous notify-only and performs no Git IO.

The driver embeds the unchanged bounded-io.js and applies the original 45-second limit to every remote operation. It creates no refs and starts no CI or native application.

Complete session captures use the prefix bool0-captured-v3:. The returned terminal object is small. The full original result remains at:

    bool0-captured-v3:reports/bool25_window0_complete_receipt_v1/actual-50480264494-root-reception-v3/memory/complete-entry-result

The complete decoded capture used for explicit storage-only continuation remains at the corresponding memory/complete-decoded-capture key. The separate function persistBoolWindow0ActualCapture(api, captured, utf8Source) performs no original entry call. It is not automatically invoked again after failure.

A missing external load while a long cell is still running is not evidence of failure. Wait for the actual terminal tool response. The V2 attempt was terminal; its complete failure remains separate.

## Validation and current boundary

The finite source review passed 100 checks. It covers the entire old/new harness and 12 forward/inverse edits, unchanged fixed entry/packet, cache and callback ordering, the exact 45-second IO code, capture-before-create/readback, and zero automatic retries.

Only two bounded in-memory storage controls executed: a first-write failure that retains the complete control result, and a two-part UTF8 fixture placing a two-byte codepoint across the 675,000-byte cut. The latter verifies the first part ends at 674,999 bytes. The earlier passing fixture and its two exact strengthening edits are preserved. These are storage tests, not archive or application receipts.

No original entry or archive has been executed for V3 yet. Root review precedes the single explicit recovery. All original application failures and incomplete-window/semantic boundaries remain in force.
