# Complete original840 host receipt: actual v3

The sole v3 call was g24:49, using the root-published source 848c517a21e5fefd2baf208359dc9eaf35bd5d7d. It returned PASS_COMPLETE_FIXED840_CAPTURED_RESULT_AND_LOSSLESS_STORAGE_ONLY. The 840 original files total 112,578,843 bytes: 112 cases with seven original files each, plus 56 complete contexts. The host did not independently download the original ZIP or entire TAR and did not rerun native, Torch, the original qualifier, or the CI.

All 1,812 callback values and the complete result were synchronously captured before output storage. The original executor stored 121 bounded outputs and its complete terminal with full remote byte readback. Maximum saved text-part size is 675,000 UTF-8 bytes. The START was also remotely read back before the decoder call.

## Read the complete result without decoding any log

Read complete-durable-terminal.json from the Ready pin. Its complete_original_result gives an ordered index and nine UTF-8 parts. Read every part in order, verify its whole bytes/SHA and continuous start/end_exclusive range, concatenate the original raw text, then verify the whole 5,422,135 bytes / d6a226feaa915a9afb5538e9c400b40c45dc6b0c40a669d0718d8503ea84ab60. Parse only after the whole identity matches. This requires no zlib or original-log replay.

## Restore one original file with the unchanged stored reader

The source Ready pins execute-actual.js, execute.js, execution-inputs.json, source-support.js and read-original-file.js. Restore the complete execution-inputs raw, verify its pin, and obtain its complete_source_bundle and complete_sources. Instantiate the original createMain3870Original840Support(U, bundle), then createMain3870Original840StoredReader(S). Call open(resultRaw, resultWholeIdentity, payloadIndexRaw, payloadIndexIdentity). The payload index is terminal.complete_original_encoded_payload_index.

Call the returned readFile(ordinal, readBlobRawString, onRange). Ordinal must be 0..839 and is bound to the fixed original path. If provided, onRange is synchronous and must return undefined; the original reader checks that it did not mutate bytes. The reader verifies each stored part, exact encoded ranges, original Base64/compressed identity, zlib EOF/Adler32, each raw interval and whole file SHA/EOF. This is a bounded restoration of the already-received original file, not an original CI/application rerun. No post-storage full840 restoration is claimed by this handoff.

## Recover the complete callback values

complete-callback-metadata stores all 1,812 callback positions and complete per-stream/per-file/window receipts. Its whole 5,714,179 bytes are preserved in nine indexed parts. The original encoded text for all 930 streams is retained unchanged in 16 parts through original-encoded-payloads/index.json; it was never recompressed. complete-metadata-storage.json points to the exact raw metadata index, 22 original metadata files and eight window indexes.

The start callback and prepared_metadata_admission callback carry additional data not repeated in the executor's callback-metadata projection. Their complete captured objects are separately stored as complete-start-callback.json and complete-prepared-metadata-callback.json. Together with the complete original result, original encoded strings, raw metadata/indexes and complete receipt rows, this preserves the callback values without storing another duplicate 37 MB callback dump. The metadata-file ordinal is retained in complete-metadata-storage.json.

## Actual IO and prior failures

complete-IO.json preserves all 251 original executor IO records: nine verified original-input cache reads, 123 actual remote blob reads, and 119 confirmed creates. Four repeated content identities were handled by the executor's exact read-only existing-SHA path, without a second create. There were no failed or unknown IO records in this attempt. Source reads are separately recorded. Subsequent handoff-blob writes are outside that original executor IO census.

Original input cache use was restricted to the nine immutable original logs. Output readbacks always used the real remote Git blob route. Full old attempts g24:12 and g24:21 remain published, including the original BOM refusal, relationship refusal, all 62 partial callbacks, and the partial storage readback failure with its exact read-only recovery. The CI's window2 finalization failure remains a failure.

Transport/storage completion does not establish numeric application semantics. qualification remains HOLD_COMPLETE_ORIGINAL_APPLICATION_SEMANTIC_REVIEW. No source, threshold, expected numerical result, original archive, branch ref or workflow was changed during receipt.
