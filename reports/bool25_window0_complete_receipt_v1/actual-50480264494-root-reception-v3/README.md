# Bool window 0 capture-first host recovery V3

The single explicit host recovery completed with `PASS_COMPLETE_CAPTURED_BOOL0_ORIGINAL_RECEIPT_PERSISTED_ONLY`. The unchanged original entry returned `PASS_COMPLETE_FIXED_ZIP_AND_ORIGINAL_BODY_BYTES_ONLY`.

## Complete actual data

The original ZIP is 30660103 bytes / SHA256 f9fd0dd2229249442d3361290c0dff5f4258a3d363708832ca6f9bf58b10094e. All 209 member bodies (225,830,476 expanded bytes), their CRC32 and whole SHA256, container ranges, original inventory and all 187 selected application file identities passed the fixed original reader. The original entry used the same attempt-1 packet, 61 payloads and all 76 ordered input-read rows (73 unique input blobs). The first 125 callback records match the durable V2 checkpoint exactly.

The complete unchanged host result is 1,074,038 UTF-8 bytes / SHA256 f5183afaa848ac281eb2d1a6509e7677a0cfd36aa2603741374b3db8e07a7148. It is stored as two ordered pieces of 675,000 and 399,038 bytes with a complete index. All callback metadata is preserved as a 345,740-byte document. The saved 96 complete small UTF-8 originals total 880,490 bytes. Larger expanded originals were fully decoded and verified by the original entry; this output does not claim new individual Git copies of all 209 expanded bodies. Their exact original ZIP remains recoverable from its previously bound 46 raw parts.

The execution made 102 immutable create calls and 183 read calls, lasting 917,768 ms. Every output blob was read back in full. The capture of the entire entry result and all callback metadata preceded every result-storage call. No callback performed Git IO. No unknown IO or automatic write retry occurred.

## Failure and qualification boundaries

The original V2 `ROOT_CALLBACK_OR_FINAL_STORAGE_FAILURE`, its full stack, last durable 125-member checkpoint, and unknown final original-entry outcome remain unchanged at publication 655cec012ed05880cc8a1062ad5e10ae43fa96ce. Input publication bad9a909895f1681f3ed5c4468f9efe2a3e69449 restored the same missing raw part; the actual packet still binds attempt 1. V3 does not rewrite either prior attempt.

The original 41,244,248 encoded characters still exceed the original 33,554,432-character single-transport bound. The separately fixed two transport partitions remain bounded independently. Bool window 1's own metadata/log/transport has not been received by this entry. Original qualification and application numerical semantics were not recomputed, and remain HOLD. No Python, native program, Torch, compiler, archived code, CI workflow, or Git ref write occurred in this host recovery.

## Review without another archive decode

Read `complete-host-result.json.index.json`, read both complete pieces in ordinal/byte-offset order, concatenate their unchanged UTF-8 strings, and verify the full 1,074,038-byte identity above. Read `complete-callback-metadata.json`, `complete-storage-receipt.json` and every row of `complete-output-roster.json` by its exact immutable blob and whole identity. This consumes stored output only; it does not call the original receiver or decompress the original ZIP. The ready object provides each complete document and source/input pin.
