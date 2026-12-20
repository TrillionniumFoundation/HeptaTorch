# Independent cold-build review of the F64 contiguous leaf reshape candidate

This is a complete independent review of `cd13f5fceff12887e1219ba73b24cd2e1eeb6d49`. The unchanged materializer reconstructed all 33 source/manifest files. A new cold build ran all 31 compilers and its linker with the original 14 limits, producing the exact expected ELF. The frozen flatten46 and shape68 suites then passed 114/114 cases and 2,338 frames on that distinct physical executable.

The fresh build receipt is 48,581 bytes / `85f0eff74e7a477fd0cc1e524d4d4c5fb102ede89d08a1603bb748f3a5e3e2d5`. The ELF is 13,803,520 bytes / `69b2bb5bab65c6b917da22b7e9f61ba7bf9d07be3ef9fd297d5e6aea73cce39b`. Source runtime is `d6669f15cb2d25234434ff8ba48c1bcd2339d5c814adedbf8c528eccaafa2a53`; its complete inverse is the original `0613c882874d69b0fa83bc64a656a9805ba4eb4bf0abb9583af6735c90fab5c3`. No old objects were reused.

The archive contains **2289 complete original files / 310658318 bytes**, preserving the 1,205 upstream originals, all independent source/native products, entire process streams and 114 case traces, complete physical ledgers, and the review-only failed preparer/finalizer iterations. Content duplicates are stored once and restored as separate files at their original logical paths and modes.

The original focused suite remains **19/20**, with its clone-parent-release status 9 failure, exit -15 and incomplete close. All four original release observation controls remain included. This review did not rerun that suite, the controls, or the root's seven Torch comparisons. It executed no Torch. Source33, original35, default-image promotion, complete PyTorch replacement and transfer of old 0613 owner-proof qualification all remain **false**.

## Restore and inspect

Run `python3 -I -S -B restore_review.py --output NEW_DIRECTORY`. This checks every encoded and decoded part, a single complete CRC64 XZ stream, the full raw tar, every original file and mode, and fresh readback physical ledgers. It runs no native process. The restored independent work tree is `NEW_DIRECTORY/originals/work`; additional archive/reader source bytes are in `originals/publication-sources`.

The complete unchanged materializer, old 0613 source, builder, compiler, linker, inspector, frozen Python bindings and 46/68 test runners are present under `originals/work/restored`. To repeat independently, use the materializer with its original basis and a new output directory, then the original builder and archived toolchain in another new directory; finally run both unchanged test controllers against that fresh executable. Full command arguments and unchanged 120/1200-second limits are retained in the corresponding `*-process/request.json` and `tests/*/request.json` files. Historic absolute paths are records and are not treated as current dependencies.

## Archive interruption and recovery

The first temporary archive attempt terminated with exit 137. Its /dev/shm index, raw tar and partial XZ were subsequently unavailable after an executor reset; no complete archive report or old container digest was recovered. The available historic observations and this explicit custody gap are retained in `evidence/prior-seal-incomplete-custody.json`. They are not relabelled as a successful archive.

All 2,282 numeric review files remained in persistent workspace. A new complete byte/mode/physical checkpoint verified 309,627,664 bytes before this separate archival attempt. Neither the native build nor the numerical suites were rerun for the archive failure. This archive uses bounded-memory streaming XZ preset 0. The numeric result scope is unchanged.

## Actual archive verification

The new streaming seal completed with exit 0 in 155.462 seconds. The independent stream reader then checked all 2,289 members / 310,658,318 bytes, all 578 encoded parts, the complete raw tar and every original mode and physical identity. It completed with exit 0 in 42.631 seconds and created no second restored tree. The complete sealing and reader streams, ledgers and source copies are preserved in the separate observation container. To restore those records, run `python3 -I -S -B restore_review.py --package observations --output NEW_OBSERVATION_DIRECTORY` in this package.

The additional observation container preserves 24 complete files / 4,115,352 bytes. It was also independently decoded and compared in full against its existing source records; its final controller, whole-original ledger and whole-part ledger are published directly under `observation-final-processes` and `observation-final-readback`.
