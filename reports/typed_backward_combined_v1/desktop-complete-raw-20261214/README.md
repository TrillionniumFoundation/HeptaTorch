# Complete retained combined2043 desktop evidence

The exact archive contains all 4,681 retained files (350,596,906 uncompressed bytes) from both actual2043 builds, earlier failed builds, frozen producer packages, the complete fresh136 and fresh24 references, the original136 and mixed6 actual gates, and every existing partial five-entry matrix record. A 1,915,719-byte manifest records every complete file and its original physical identity. The archive has 4,682 regular members including that manifest.

The retained runtime conclusions are:

- The entire original136 automatic gate and its 2,729-file physical replay passed.
- The complete mixed6 integration gate and its 287-file physical replay passed.
- The explicit combined216 original24 gate passed. The larger desktop five-entry matrix remains incomplete after ENOSPC: inherited212 has zero-byte receipts, and inherited213/214/215 did not start. Every failed/empty record is retained unchanged.

Both current native images use source `d2dcab4179fcd712bcffe687687920227e40cc482f738e9a5e70043dc639518b` and ELF `0fb77e7ed6e2f275782da4ccffc0aa83522c798171a8069f72bc188527e0b6fd`. The archive retains their complete current artifacts and recorded parent bindings. Separate physical ancestor images are outside this archive; independent CI run49485818668 reconstructs all ancestors and runs all three complete gates afresh.

## Reconstruction

The compressed archive is 16,402,412 bytes with SHA-256 `da35b1d5e6ae05f692924be149757add60d0a986cf88cf0d946d6541160142d6`. Publication uses three binary fragments because the connector rejected the single base64 request at its16-MiB request limit. The fragments retain the original compressed bytes in order.

Run from a checkout containing this directory:

```sh
python3 -I -S -B reassemble.py --output /an/unused/path/complete2043-desktop-builds-and-raw.tar.xz
```

The helper checks all three fragment hashes and Git object identities, the contiguous offsets, the entire reconstructed SHA-256, and the complete written output. It creates a new destination and refuses to overwrite an existing file.

## Verification history

The first writer finished the compressed archive, but its indexed XZ verification repeatedly decompressed earlier data. It was explicitly cancelled; its terminal authority remains cancelled/exit-15. A separate sequential reader reused the same completed compressed bytes, rehashed all4,681 members, drained the full XZ stream, and re-read every original source file and physical identity before and after. That reader finished with authoritative exit0 and complete durable streams.

Archive integrity and the retained runtime conclusions above are recorded separately. GitHub publication readback has now passed in independent H job `1a278bbf953-10ced-1cc0f`: every committed fragment was downloaded in full, the downloaded reconstruction helper actually ran, and the resulting complete archive matched the original byte for byte. The exact report, all 32 range receipts, two retained failed transport attempts, complete streams and terminal authority are in `publication-readback-v3`. Full PyTorch compatibility remains incomplete.
