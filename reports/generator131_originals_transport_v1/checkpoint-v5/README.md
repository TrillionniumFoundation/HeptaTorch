# Partial transport checkpoint for the original Generator131 archives

This checkpoint preserves exact prefixes of two completed desktop archives while their transfer continues. It does not qualify either complete archive and starts no native or Torch process.

| Original archive | Verified prefix bytes | Total archive bytes |
| --- | ---: | ---: |
| Original 96 | 3,596,288 | 17,228,048 |
| Remaining 35 | 3,404,288 | 25,427,884 |

The first 524,288 bytes of each prefix are already stored in `reports/generator131_originals_transport_v1/checkpoint-v4/` at commit `911c668798e455e2025367a18bfb460174e38ccc`. The pieces here continue at that exact offset. `checkpoint.json` binds every continuation piece, both full prefix hashes, the fixed remote paths, versions, and expected complete archive hashes. The two ledgers identify every accepted text shard and its original byte offset.

The desktop transport only represents each 48,000-byte archive span as canonical base64 text. Both original XZ files remain unchanged. `text-manifest.json.gz` is the complete fixed manifest, recovered through the two original read receipts alongside it. `text_transport_producer.py` is the exact original transport producer, retained for provenance; this checkpoint does not rerun it.

`lossless-original-response-templates.json.gz` preserves all 63 original transport receipts without duplicating the archive bytes inside their base64 fields. For each receipt, decode `template_base64`, replace each unique marker with canonical base64 of the indicated verified prefix span, then verify the complete reconstructed byte string against its recorded byte length, SHA-256, and Git blob SHA-1. The original creation script performed that complete byte comparison against every original raw response. Failure receipts are retained whole with no replacements.

`compact_checkpoint.py` is the exact local checkpoint producer; its source paths describe the original execution and are not a new remote execution recipe. `recovery-readback.json` records a second complete local reconstruction of all prefixes, receipts, and accepted shard identities. No complete XZ checksum, archive member population, Library upload, or numerical qualification is claimed by this partial checkpoint.
