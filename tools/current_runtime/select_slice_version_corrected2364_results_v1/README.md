# Corrected select / slice Version: actual native results

This package preserves the five completed stages for the corrected 2,364-function HIA source published in `ac6fcdb527ccd742cdb6829c54c0465066a27c50`. The source removes the construction-time internal Version increment in select_backward60003 and slice_backward60004. Public mutation increments remain in place.

## Actual results

| Stage | Complete result | Scope |
| --- | --- | --- |
| Own cold build | 42 new objects plus link; 43 tools; all 132 artifacts; exit 0 | ELF 8,978,432 bytes, SHA-256 `01acaf40512cfbd8bdcfcde6938aa1aaca4a1f5e1b327d799f560db58c2675ca` |
| Select native | 72 recipes × two release orders; 144 lifecycles; 3,288 frames; 5,424 Owner observations; 1,152 snapshots × 17 fields; exit 0 | New corrected ELF; finite local model |
| Select retained replay | All original native files and Owner blocks consumed; exit 0 | No new native or Torch execution |
| Slice native | 132 recipes × two release orders; 264 lifecycles; 4,824 frames; 7,536 Owner observations; 2,112 snapshots × 17 fields; exit 0 | Same corrected ELF; finite local model |
| Slice retained replay | All original native files and Owner blocks consumed; exit 0 | No new native or Torch execution |

Every original wrapper has complete stdout and stderr, exit 0, and no forced cleanup. The source SHA-256 is `ed53cd57c3806cf24de54abe94ca9caeebca480fac75ccd4458dd2824ceec9fb` (7,358,521 bytes). Original records, physical metadata, and historic failures are preserved without normalization.

## Complete records

[recovery-master.json](recovery-master.json) links all five original reports, manifests, source containers and original process SDKs. [five-stages-index.json](five-stages-index.json) locates all 41 base64 archive carriers, with 35 distinct carrier bodies. [complete-filemap.json](complete-filemap.json) lists all 6,186 archived regular files and their 190,896,871 total bytes, including cross-archive copies. The original full manifests retain exact integer metadata. Restored inode and timestamps are separate facts.

[ROOT review](root-complete-record-review.json) freshly verifies all 62 distinct complete Git bodies in this package. This publication retains the archives and original results. A separate receiver is restoring and checking the archives after the local executor disconnected; it does not rerun the original cold, native, pure, or Torch processes.

## Remaining qualification

The previous independent official select run had 504 output.version differences and remains recorded as a failure. Strict comparison of the new select records with that original official capture is pending. Slice Version 0 currently follows the fixed official dispatch source; a direct official slice observation is still pending. The historical source master retains its original null execution slots; these new results are appended separately.

The extra full before/after finite-source inverse packaging session 88190 has no collected terminal result after the disconnect. It is not restarted. All five completed stages and their current execution sources are already preserved here.

This finite result does not close automatic AD graph integration, full native declarations, devices, out variants, or complete PyTorch compatibility. The default remains 800 functions / 15 units. Complete contracts remain 0 / 2,590 native declarations, 0 / 688 derivatives, and 0 / 17 systems.
