# Exact compressed adjoint evidence transport

**Status: PASS_COMPRESSED_TRANSPORT_ONLY.**

The entire existing compressed file was independently read at one fixed H version, transported in 15 immutable Git envelope blobs, and verified byte for byte on complete Git readback. This worker created unreferenced blobs only and did not update any Git ref.

## Source and verified compressed identity

- Repository: `TrillionniumFoundation/HeptaTorch`.
- H host: `ai395`.
- Path: `/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-adjoint-current-diagnostic-v1/COMPLETE_CURRENT_SOURCE_RELATION.json.zlib`.
- Fixed H version: `66306:93721192:7447116:1798573504149635269:1798573504149635269`.
- Complete compressed length: **7,447,116 bytes**.
- Independently verified compressed SHA256: `83d1ab61d50a1bf75cf4da4de294cb369b3f4e72fa735023bc181cec6ccdc597`.
- Reads: one `file_info`, followed by 114 sequential `binary_read` calls, each limited to at most 65,536 bytes and bound to the fixed version.
- The final chunk is [7,405,568, 7,447,116), 41,548 bytes, with `eof=true`. Exactly one EOF was observed.
- The first 14 envelopes contain 524,288 compressed bytes each. The final envelope contains 107,084 compressed bytes.

Every original H MCP result, including its complete original base64, is preserved. The metadata envelope contains the original `file_info` result; each part contains its original `binary_read` results in `h_calls[].result`. Per-result pins use UTF-8 `JSON.stringify(original MCP result)`; separate pins also cover every original text content block.

## Scope of verification

Only the compressed bytes and their exact transport were validated. No decompression, report JSON parsing, model execution, compilation, linker invocation, host process launch, existing-file modification, or Git ref update was performed.

The coordinator supplied this existing report declaration for provenance only: decoded length **32,857,353 bytes**, decoded SHA256 `b5ade20867a23b1e2ec829cf5a046bb4a3e274a6a3bf404b808b4830e945169c`. That decoded pin was **not independently verified** during this transport. No report conclusion or SOURCE status is promoted by this delivery.

## Complete ledger

`COMPRESSED_PARTS_LEDGER.json`:

- Git blob: `646d4f6dd9b51210c40a43f57be1156f62d5fb42`
- Bytes: 145073
- SHA256: `bf982cc0168d4b6b8349114bdfdf3cd4e86fab4abff1c048171a1cefdb1be67b`

The ledger records every envelope's full Git SHA, UTF-8 byte length, SHA256, original compressed range and range SHA256; all 115 original H receipt pins; every part's Git create receipt and full fetch receipt pin; and the complete contiguous-range verification.

`TRANSPORT_METADATA.json` is blob `507023d995e711297ea0b6b5dff3b18003058082`, 2741 bytes, SHA256 `52b4f77a76e90edd3e5c920b935584dae5892bbc03ee8eab082016133a0507e0`.

## Parts

Offsets are zero-based; the end is exclusive. The filename for each part is `adjoint-compressed-part-NNN.json`.

| Part | Original compressed range | Compressed bytes | Exact envelope Git blob |
| --- | --- | ---: | --- |
| 001 | [0, 524288) | 524288 | `6de7ce6383ab21d1aea3fb9442c3160118d0f8f9` |
| 002 | [524288, 1048576) | 524288 | `a74a1f0ef551e991be1eadf0bfa6e389e1b7174a` |
| 003 | [1048576, 1572864) | 524288 | `975d37b936555ee9baf34f294f3900dfab66ddf7` |
| 004 | [1572864, 2097152) | 524288 | `b92cdd5d7b31a0f93c3d3e2d3ea4e92402e1e6c4` |
| 005 | [2097152, 2621440) | 524288 | `45b89ffd38cf8d7c6a6ccc500caf8efb736bbe67` |
| 006 | [2621440, 3145728) | 524288 | `098f4619ff28c9b6efcaffd6e472805218bb84d1` |
| 007 | [3145728, 3670016) | 524288 | `75a21d951085432f1d8bbbc2f13a8023d9b5831f` |
| 008 | [3670016, 4194304) | 524288 | `dadca6665bb1ea721b107a00debee88e785c76a3` |
| 009 | [4194304, 4718592) | 524288 | `f295d0e8f79da96f8af9125223934117808d9da8` |
| 010 | [4718592, 5242880) | 524288 | `765c2fc85893cb1904373ceb92b7f02e4190fc2c` |
| 011 | [5242880, 5767168) | 524288 | `00ee07c6fd6b93fb48cc32c20f4d9255f573276c` |
| 012 | [5767168, 6291456) | 524288 | `1c1e7714e50e554ce97d42a77a4829514a316e45` |
| 013 | [6291456, 6815744) | 524288 | `6e7bcbb95d86588f095537c148582030ab682fd2` |
| 014 | [6815744, 7340032) | 524288 | `0d6230ba21b91702c3d20860be7e6744361628d4` |
| 015 | [7340032, 7447116) | 107084 | `15d385a3cfb1ed0fd3faa427aaa5ea7adf4c4d3f` |

## Reconstruct the original compressed file

Fetch each whole envelope by its Git blob SHA and verify the envelope pins in the ledger. Process parts in ascending order and preserve each envelope's `h_calls` order. Parse the original MCP text result, base64-decode each `data_base64` value separately, and concatenate those byte chunks after checking offsets, lengths, fixed version, per-chunk SHA256, and the final EOF. Do not concatenate the base64 strings directly, because individual chunks have padding.

The concatenated output must be exactly 7,447,116 bytes with the compressed SHA256 above. This reconstruction requires no decompression. Git readback equality, contiguous coverage, chunk hashes, receipt pins, part hashes, and the whole compressed hash have all passed in this delivery.
