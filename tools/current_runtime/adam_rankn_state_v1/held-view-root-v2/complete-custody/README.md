# Complete original Adam held-view custody

This delivery preserves every file in the two fixed work roots used for the 82680 step-two diagnosis and the final 38b5 HIA repair. It contains 724 original files and 167,739,713 decoded bytes. The original ZIP is 32,137,762 bytes, SHA256 3a394673f7b551b1a42f41124e4e6bfe7bbc84936b4f7e0b6896885d2da3e3cc.

All 62 ordered base64 carrier files are present as complete Git blobs and were fetched in full and compared to their original bytes. Both compressed carrier and decoded ZIP identities are fixed. Every ZIP member was checked through full CRC, raw DEFLATE end-of-stream, SHA256, Git body identity, and exact full-byte readback. The original inputs were reread with all nine recorded filesystem identity fields unchanged.

The initial complete capture passed in session 78354, CPU 22.307256904 seconds and wall 22.597208238999883 seconds, within 60 CPU / 90 wall seconds / 2 GiB. A second portable restoration passed in session 75652, CPU 4.601719972 and wall 4.657939993 seconds. The complete restoration report records every new file identity. Historical inode/device/ctime identity is never transferred to a restored file.

## Restore without executing archived code

From a checkout containing this delivery:

```sh
python3 -I -S -B RESTORE_COMPLETE_ACTUAL.v1.py --frozen carrier --output /absolute/new/restoration
```

The output is:

- original/history-step2-v1/: all 319 original diagnostic/intermediate files, 37,942,490 bytes.
- original/current-held-view-root-v2/: all 405 final source/model/native files, 129,797,223 bytes.
- REPORT.json: every restored byte identity and explicit new physical identity.

The complete current 113-file package is under original/current-held-view-root-v2/source-v1/package. Its runtime is the fixed 38b5a8b26f883d6de0a239994b9281fa911893681357752c238cfbb305b53bac candidate. All 64 actual new objects, link request, image, raw model buffers, legal public traces, process reports and controller source are present. No archived worker, VM or native image is executed by the restoration utility.

The archive intentionally retains session 45780 as FAIL_RESOURCE and session 48175 as the legal public view-root failure. Historical damaged-Owner workers are evidence only and must not be run. No later success changes their old outcomes. Source/AST mutation checks are a separate static category.

This is a complete capture of these two work roots, not a claim that every external toolchain dependency resides inside them. The exact parent82680 complete custody and previously fixed original compiler/linker/parser remain explicit external dependencies. Root's MACHINE64 and precision's native28 results have their own deliveries.

The core delivery is ec21579b354f5fe9b7990b02c078f566ea029d88. Its statement that the custody installation ledger would follow was a core-stage handoff state; all original carrier parts were already frozen then. This delivery completes that installation inventory. No original execution record has been edited. No cgroup, full SOURCE, arbitrary Owner, or full-PyTorch qualification is granted by archiving or restoring bytes.
