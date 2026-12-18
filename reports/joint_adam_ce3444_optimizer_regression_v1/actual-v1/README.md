# Joint3444 optimizer and triple-matmul regression

This package records actual regression on the same joint3444 source and native image as the separately developed CE/NLL implementation. It does not qualify CE/NLL numerical behavior or rankn owned optimizer cases on this image.

- Source: 11250197 bytes, SHA256 db68c77240d2d048de1ac3da3a7769144c6ca3b499af53d5888e140e0e50e3f7.
- Native: 12668928 bytes, SHA256 4ee65d6833520767ae53544b79292c927f6f7e24bca3dde1269bf0e222f4016c.
- Original optimizer16: 187 snapshots, 1962 protocol frames, zero mismatches.
- Original optimizer68: 408 snapshots, 3994 protocol frames, zero mismatches.
- Original lifecycle5: 229 protocol frames, 60 exact expected values.
- Original triple16: 324 complete snapshots, 4536 original observer fields, 1504 frames and 3008 full Owner endpoints, zero differences.

The frozen reference observations are reused without executing Torch. Numerical limits, signed-zero handling, all 14 observer fields, original ownership and lifecycle checks remain unchanged. Only the exact source/native bindings changed in the two optimizer comparison drivers; the lifecycle driver remains byte-identical. driver-binding-inverse.json records the complete inverse checks. Triple observer and strict comparison bodies are unchanged.

The first optimizer launch stopped before numerical execution because the original driver still contained the previous image hash. The authoritative failed status and full streams are retained. The second launch changes only these exact image bindings and passed. Historical failure is not removed or reclassified.

The raw archive contains all 1141 complete original files and 919 unique content blobs, including every request/response frame, full Owner records, observers, summaries, unchanged observer/comparator source and the complete paired-build report. Frozen fixed-reference observations and source, aggregate HIA, native executable and toolchain bytes are pinned and reread by the actual join; those large binaries are not duplicated in this evidence archive. The full qualification report rereads all its inputs and binds source, native, paired build, frozen references and observed results. No metadata-only substitute stands in for raw evidence.

Run `python restore.py` to verify every archive and file byte without materializing. Run `python restore.py --output /fresh/path` to materialize all files as mode0644 ordinary single-link files. The five base64 parts reconstruct the original compressed archive exactly. Operator receipts and streams are preserved as original tool JSON text so 64-bit fingerprints are not rounded.

The export job 1a288d1d68d-774e-50e3 is authoritative exit0, complete stdout323 bytes and stderr0, both EOF, without truncation. Full PyTorch coverage remains incomplete.
