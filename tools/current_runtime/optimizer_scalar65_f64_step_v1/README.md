# Complete scalar65 F64 optimizer source and recovered native builds

HTOPT065 version 1 adds full binary64 Adam / AdamW option words and binary64 parameter steps. The previous HTOPT064 contract and existing entry points remain separate. The 27 new functions include the six fixed-point power helpers; only the two outer entry/frame functions replace parent definitions. The exact complete parent inverse and 3,757 unchanged parent bodies are recorded in source/derivation.json.

This publication restores the complete 3,786-function source and verifies two actual native builds after a Primary execution-environment reset. All 66 source/object/link/image products are byte-identical. Complete source: 12,243,123 bytes, SHA-256 6b017e067262d460fd415c6475ba78f9ee10a88cfcbc3155277f2595001c3887. Projected source: 11,127,891 bytes, SHA-256 0329583049dda01ce51c3778cb8efd3bae4f070b6add88a62316b72471e252a7. Native image: 12,996,608 bytes, SHA-256 b795bfe99ec44a177824dddde1f26b9a8974e79d1c9c16c852bd35e546781bbf.

## Reproduce

From this directory, run:

    python3 -I -S -B reproduce.py --output /absolute/fresh/output

The closed source index verifies every payload. The selected-base archive contains the exact previous source, original checkers, projector, partitioner, compiler, linker, and previous public interface consumers. Its two parts are each at most 1 MiB. The restorer verifies all 95 original files and 93 unique content blobs. The source is rederived from complete parent bytes and compared to the separately compressed full source before native builds. The unchanged frozen builder uses its original per-operation limits.

## Evidence scope

The fresh recovery build evidence records actual child arguments, exit codes, complete stdout/stderr, paired product hashes, projection and build reports. The old unpublished temporary numerical evidence and its archive were lost during the environment reset. Historical observations are not substituted for fresh archived numerical results. This packet does not qualify numerical compatibility, original14, original35, or the full PyTorch rewrite. Fixed-PyTorch wide-option and Storage consumers are separate ongoing qualifications.
