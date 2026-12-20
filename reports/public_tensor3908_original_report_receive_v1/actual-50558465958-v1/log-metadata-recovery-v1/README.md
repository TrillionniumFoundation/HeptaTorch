# Actual Tensor3908 receiver metadata and exact missing-path diagnosis

The original ordinary Tensor3908 run 50553892940 succeeded. Its read-only report receiver run 50558465958 / job 156003245557 failed at select_original_members before application-file extraction. That original receiver conclusion remains FAILURE.

All eleven files exported by the failed receiver are now retained: the complete 16,446,169-byte original manifest in twenty-five canonical-base64 parts, and ten complete small metadata files, plus the original export inventory. There are thirty-five distinct file parts and thirty-six distinct streams including inventory. The unchanged exporter measured 16,531,289 raw bytes and 3,138,252 encoded characters including inventory.

The first hosted attempt g2:82 genuinely failed on the initial immutable GET for the last 436-byte workflow-context part. Its original body-less UNKNOWN tool response, full 262-event IO, stack, ten whole-file receipts and thirty-four durable parts are unchanged. No create was dispatched for that last part. A later read-only query returned explicit404. Root separately authorized exactly that one original stream to be decoded again. The separate g2:99 recovered the 436 bytes, verified the original raw and compressed identities, created the exact previously intended Git blob, and read it back completely. The total actual decoder-call census across both attempts is thirty-seven, with one repeated 436-byte stream; the remaining streams were not decoded again.

The complete saved manifest was independently reassembled from its already durable twenty-five base64 parts, without an inflater or archive read. All 44,386 original rows and unsafe integer lexemes are retained. It records 4,159,221,547 original regular payload bytes and no hardlink rows. Exactly one of the receiver's sixteen required paths is absent:
runner-temp/hia-public-tensor-main3908-native/public-cli.json

The original workflow explicitly read that file as bytes and wrote the same bytes to:
runner-temp/hia-public-tensor-main3908-native-launcher/public-cli.json

That launcher directory was included in the original archive, while the native root directory was not. The manifest contains the actual copied file: 563,079 bytes, SHA256 8b65e1792931de4c6d1a0bf3c35dd78a02f04df92fc07401d61539ece6f4215d. The existing selection already contains this copied report. Its complete current population is 158 files / 33,880,354 bytes; every selected member is within the unchanged16MiB bound and the total is within64MiB. The future complete selected-export encoded size remains unknown and the4MiB limit is unchanged.

The narrow correction therefore requires explicit provenance for the captured original byte copy and the actual archived path. Deleting the complete launcher-report requirement would not be a valid correction. No production source was changed by this receipt package. No original ZIP was reopened or downloaded, no native/Torch process ran, and no numerical qualification was granted.

Replay:
- source/inspect-saved-manifest.js exports inspectTensor3908SavedManifest(input, deps, readBlob). deps contains U, UTF8, codec.decodeBase64, parseJSON, streamingSHA256. The frozen complete result has109 checks. This reads only existing parts and fixed sources; no inflater is passed.
- source/verify-complete-metadata-join.js exports verifyTensor3908RecoveredMetadata(input, U, parseJSON, read). The frozen complete result has109 checks /28 small immutable reads and does not read or decode raw parts.
- Actual execution sources, STARTs and original terminal failures are evidence, not replay commands. Do not restart either actual entry.

Window1 of the independent fixed1071 task is already complete and published separately. This package does not start window2.
