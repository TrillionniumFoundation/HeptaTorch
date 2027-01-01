# Complete result-log compression, offline candidate

This delivery prepares a future log emitter and independently reads every exact result byte from its compressed output. It does not modify the old workflow, its checkout manifest, its TRIGGER, or the original Actions run.

## Observed result

The complete historical emitter stdout is 3,138,396 bytes. The new encoded compressed log is 1,176,715 bytes, a 62.51% reduction. The independent reader recovered the exact original stdout and all 67 original files (66 allowlisted results plus the original census), totaling 2,292,257 bytes. The complete reverse index locates every original byte range in the inner base64 records and every compressed-stream range in the outer records.

The offline producer, independent reader, and final whole-file join exited zero with both EOFs. Their supervisor-observed CPU was 0.391583, 0.318291, and 0.307937 seconds. All retained the original 30 CPU seconds, 45 wall seconds, 256 MiB address-space limit, and nice 19. The 8 MiB decoded original limit is unchanged. A separate 16 MiB bound limits the existing JSON/base64 framing; it does not enlarge the decoded payload allowance.

## Source relationship

`prepared/EMIT_RESULT_LOG.v2.py` preserves the complete literal 66-file allowlist, all original file and census helpers, physical-identity rereads, file framing, and resource checks. Six explicit text edits buffer the existing V1 records and emit a bounded zlib/base64 V2 envelope. The complete old/new sources and all inverse edits are in `COMPLETE_EMITTER_V1_V2_INVERSE.json`.

`READ_COMPRESSED_RESULT_LOG.v3.py` independently validates both envelopes, chunk extents and order, complete SHA256/Git identities, zlib EOF/no tail, census joins, original limits, and the expected source head/run. It preserves raw census bytes and physical timestamps. It does not infer application success from transport success.

The actual historical job log has a UTF-8 BOM at byte 0 and another at byte 2,099,137 (one-based line 615). The first new reader recognized only the first BOM and strictly failed at 276/277 records. A later offline join initially used a zero-based line number as a one-based number and also failed. Both failures, their exact controllers, requests, terminals, stdout/stderr, and complete inverse repairs are retained. The final reader skips a line-start BOM only immediately before a GitHub timestamp; it does not strip BOMs from payloads or rewrite the original job log.

## Actual scope

The future emitter's `record` and `flush_pack` helpers were executed against the fixed historical raw stdout. Its future `main` was not rerun against old result directories. The reader CLI and independent byte-range join were actually executed. No Torch, tensor VM, native compiler/application, or Actions job was rerun. The original run 53202693692 remains a workflow failure from its one-minute log-print timeout, with its computation stages separately preserved as observed successes. This offline result does not claim that the GitHub one-minute print step has been retested.

## Restore the complete transport

Use the original bounded runner with the reader's original 30/45/256 MiB settings. The reader's input is `packed-v2/PACKED_LOG.txt`; output must be a fresh directory. For this exact offline observation, use head `9dde01267b9c5d6d016340736dabc80d80d4f67a`, run `53202693692`, attempt `1`, expected inner bytes `3138396`, and expected inner SHA256 `2370fa2c68a63e8bccfacb48556486d5ce4e5f768c0449dbf4e76fb6e4dab772`. The actual complete invocation is preserved in `reader-process-v1/REQUEST.json`.

Future integration requires a separately reviewed checkout manifest binding the new emitter and a new explicit workflow identity. No active trigger or permissions change is part of this delivery.
