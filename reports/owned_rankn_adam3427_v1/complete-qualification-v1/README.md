# Completed CPU F32 owned Adam/AdamW rank 5-64 qualification

The implemented 3449-function HIA source and its actual paired native image passed the complete declared matrices on that same image. Source: 11246732 bytes, c83684ffa80add4aeaa894b2fb1615324305bbc9c6daaf8206a6a7af9b7db0eb. Native: 12660736 bytes, 3d4e735a463a852a3d358c431de0e3337c1bf6befaf0621670d759e8681a6944.

- The original 84 optimizer cases passed 595 snapshots with zero mismatches; their original five lifecycle controls passed 229 frames and 60 exact values.
- The 48 newly registered rank5/rank64 cases passed 384 snapshots and 4344 frames. There are 29494 observed values: 26799 bit-exact and 2695 within the unchanged absolute 1e-6 plus relative 1e-5 policy. Signed zero remains exact. All 12600 compared metadata fields passed.
- The six additional high-rank lifecycle cases passed 266 frames and 56 exact values.
- The original 16 triple-matmul cases were rerun on this image and compared with the unchanged completed reference: all 324 tensor snapshots and 4536 original fields matched. Their 1504 frames include 3008 complete Owner endpoints.

The original 84-case and triple16 Torch references were reused, never sampled again. The only new fixed reference is the exact48 matrix. Its original eleven predicates, same private child identity, full before/after custody and exclusive-lock release all passed. The old outer display literals accidentally remained 68/408; the unchanged raw report is preserved beside an explicit erratum. Its executed admission checks and actual rows require48/384.

The first native48 launch remained historically UNKNOWN. After its original job directory was observed absent, its exact request digest was future-fenced; the original request was not replayed. The separate v2 identity completed successfully. The first pure evidence join failed because it compared the original lifecycle report's SHA256 strings to pin objects. The exact schema correction and both original job records are preserved; no numerical thresholds or runtime observations changed. Two earlier launch receipts are also republished as raw tool text so their large integer fingerprints remain lossless.

## Complete original bytes

The nine base64 archive parts preserve all 1021 original files (837 unique contents), including complete fixed references, all native traces, original request/response binary frames, before/after custody reports, process evidence and frozen observer source. The 4529890-byte gzip expands to a 43814996-byte content-addressed JSON archive. Repeated identical custody files are deduplicated by exact content, with all original paths and identities retained in the manifest. `restore.py` verifies every part, whole archive and individual file. With no arguments it verifies only; `--output <fresh-directory>` materializes all files as independent ordinary files. The most useful complete reports are also readable directly in this directory.

Qualification is limited to the exact CPU F32 leaf, geometry and matrix domain in report.json. The native optimizer observer does not expose is_leaf as a metadata query; leaf status is enforced by the HIA admission rule. This evidence does not qualify another native image, other dtypes, nonleaf high-rank parameters or arbitrary overlapping layouts. It does not claim the separate H source-Make 8GiB gate or a full PyTorch rewrite.
