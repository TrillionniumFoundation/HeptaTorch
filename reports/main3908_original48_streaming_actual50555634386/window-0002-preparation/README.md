# Fixed1071 window 2: read-only preparation

This package prepares the original successful delivery job 155998393565 from run 50555634386, attempt 1, head a7453c6b8938297a9565c2a8e888c967635c18e2. It does not authorize or perform actual host payload reception.

## Complete original records

The original run, attempt jobs page, artifact page and dedicated job log were obtained from their supported GitHub interfaces, frozen as complete UTF8 blobs, and read back in full. The job log is 3,459,024 bytes with SHA256 1538e5dad6a9473686631dd49435b950e2945ea93413b22e05aa2431aaac55fd.

The returned parent run snapshot is queued with null conclusion. The selected window 2 job is completed/success, with all required steps successful and only the unused failure-export step skipped. Both facts are preserved. The complete artifact page has six entries; this package does not require an artificial one-artifact page or parent-run success.

## Pending result and exact cross-window boundary

The original 4,973-byte loader and all twelve fixed host sources are unchanged. Its metadata-only operation passed all 18,443 original plan checks. The preparation wrapper adds 68 checks and the official/source binding review adds 510 checks. A fresh replay read 37 complete immutable inputs and reproduced both complete result texts exactly.

Window 2 contains 197 parts, ordinals 508 through 704, referencing 181 files. Exactly 180 whole files, ordinals 508 through 687, are eligible to finish in this window. No prior part is needed.

File 688 is admission/wide-source/prepared/source/source-admission.json, 4,868,694 bytes, SHA256 83b3fd011742a70bd3e4082878a433bcebac4fd9eb3833d76b65e17e13f1a8e8. It contains parts 704 through 711. Only its first 675,000-byte part 704 belongs to window 2; parts 705 through 711 belong to window 3. The unchanged executor therefore excludes file 688 from W2 finalization and requires the saved part 704 index when W3 finishes it.

The source plan accounts for 27,597,167 raw part bytes, 31,790,861 referenced whole-file bytes, and 3,178,380 prepared encoded characters including the prepared index. These are prepared metadata values. Actual delivery-proof encoding and its final complete 4 MiB budget remain for actual reception. The last 164 priority case files are ordinals 508 through 671.

## Preserved source-reader corrections

The initial auxiliary projection used ordinary JSON.parse, which could round physical nanosecond integer fields. Its complete source and result are retained. The corrected projection uses the existing strict lossless JSON parser; all 181 complete source rows, including exact physical integer lexemes, are bound to the original plan. The original loader's pending output was already lossless and remained byte-identical.

The wrapper's complete 68 diagnostic labels are sorted before return, preserving all labels and duplicates. This avoids dependence on completion order of parallel source reads. The read roster itself records request order. The complete before/after sources and inverse edits are retained.

## Replay

Load ready.json and its complete_replay blob, then call:

    new Function("return (" + replaySource + ");")()(ready, readBlobRaw, onEvent)

readBlobRaw receives {blob_sha, bytes, sha256} and returns the entire immutable UTF8 Git blob. The optional synchronous onEvent callback receives complete stage text before byte comparisons and must return undefined. The replay checks source and metadata only; it has no actual publication tools and supplies no execution START.

The complete profile, original loader, original executor, dependency map, exact pending result, full lossless selected plan, complete official records, source correction history and fresh replay receipt are included or bound through complete immutable input pins. Existing metadata/source originals are reused without relabeling earlier window records.

## Actual boundary

No original encoded stream was inflated or decoded; no actual START, canonical payload part, part index or whole-file receipt was created. No native, Torch or application process was run. No repository ref was written. The local W2 START, part 704 and whole-file 688 keys were null; this is a local observation, not a claim about all unreachable repository objects.

Root must explicitly authorize actual W2 reception and bind a durable START to the exact pending input. This package grants no full1071, native, application, numeric or resource qualification.
