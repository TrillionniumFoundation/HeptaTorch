# Independent F64 reshape candidate review

This packet independently reviews commit `cd13f5fceff12887e1219ba73b24cd2e1eeb6d49`. It restores the complete published inputs, reconstructs the source, cold-compiles a new executable, and runs the unchanged flatten46 and shape68 suites. The new finite results are **46/46 and 68/68**. The original focused suite remains **19/20**, including its clone-parent-release failure and all four observation controls.

## Actual independent execution

| Step | Result |
|---|---|
| Public package | All 141 complete byte bodies and modes verified; three exact namespace trees independently recomputed and matched fetched commit directory entries |
| Original restoration | All 1,205 members / 188,273,116 bytes; full bytes/modes verified; all restored physical identities unchanged throughout the review |
| Source materialization | All 33 files / 24,186,985 bytes reconstructed from original 0613 source and completely equal to the archived candidate |
| Fresh cold build | 31 compiler processes and one linker; all exit 0, both EOF, empty stderr; 97.948598598 seconds; no object reused |
| Product comparison | All 31 objects, complete link request and executable byte-identical to archived candidate products |
| Independent resource check | All 37 build inputs, unchanged 14 limits, whole source partition, object relocations and fixed stack inspection verified |
| Fresh flatten46 | 46/46, 704 complete frames, 14.067637274 seconds, all native closes clean |
| Fresh shape68 | 68/68, 1,634 complete frames, 25.072724985 seconds, all native closes clean |

The new source is 11,888,527 bytes / `d6669f15cb2d25234434ff8ba48c1bcd2339d5c814adedbf8c528eccaafa2a53`, with 3,748 projected functions. Its manifest is 8,459 bytes / `e63ac98b67b684c4459c64e254f65996a6365eeff3ef0868faa3ad921ed09052`.

The fresh executable is **13,803,520 bytes / `69b2bb5bab65c6b917da22b7e9f61ba7bf9d07be3ef9fd297d5e6aea73cce39b`**, mode 0500. Its distinct build receipt is 48,581 bytes / `85f0eff74e7a477fd0cc1e524d4d4c5fb102ede89d08a1603bb748f3a5e3e2d5`.

The unchanged builder is 18,797 bytes / `7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46`. The archived compiler, linker and inspector were used unchanged. Each native tool retained its 120-second limit and the stage limit remained 1,200 seconds. External calls are 32,403 / 32,768. Maximum stack path is 359,344 bytes; required stack including reserve is 363,440 bytes. All 14 limits and 31 resource rows are recorded in full.

## Source review and honest scope

The complete two before/after bodies, new helper, materializer and frozen builder were read. The unchanged materializer verifies the whole inverse to original `0613c882874d69b0fa83bc64a656a9805ba4eb4bf0abb9583af6735c90fab5c3`. Every reconstructed source/manifest file was then independently compared in full. Only units 26 and 27 change. The supported subset remains contiguous F64 owning-leaf/clone parents, rank 0 through 4 and at most 256 elements, including scalar and empty geometry. Arbitrary derived or noncontiguous parents remain outside this increment.

The candidate commit retains the rest of the repository. The first review preparer incorrectly compared the three-directory tree with the entire commit root. Its complete assertion failure and source are retained. The corrected preparer checks the exact selected trees: tools `b11224c02c2ee840a9324eb3a17c5e69ac406a66`, tests `ad924ba7ccc7049ccab1e4812beef2df724f2c68`, reports `3d04484b64159fbfccd72354e8728a7d53fa8097`. Three failed recursive-tree transport reads are preserved; bounded commit/directory reads succeeded. No target code changed.

The first review-only finalizer used metadata field names as filenames. Its complete failed record is retained. The corrected finalizer uses the actual binding's `stderr.bin` and `stdout-after-responses.bin`, then verifies all complete stream pins, 114 native terminations and 2,338 frames. No numerical run was repeated for that correction.

The original focused run is still FAIL, 19/20. `clone-parent-release` returns native status 9 before backward. Its 15-frame trace retains exit -15, `clean_eof=false` and `binary_after=null`. It was not rerun or replaced. The four original controls show old-image clone-only release succeeding, and old/new clone-with-view release returning status 9; their caught-refusal follow-ups and clean closes retain their separate observation scope.

This review executed 114 new numerical cases, not the earlier focused20 or the root's seven Torch comparisons. It used no Torch. **Source33, original35, default-runtime promotion, full-contract completion and transfer of old 0613 owner-proof admission all remain false.** Complete original bytes do not transfer historical physical qualifications.

## Complete custody and reproduction

Run `python3 -I -S -B restore_review.py --output NEW_DIRECTORY` to restore every indexed original, including all frozen inputs, review-only failed iterations, fresh source/product/process/trace files and physical ledgers. The reader checks a single complete CRC64 XZ stream, the full tar, every indexed content body, and every member byte and mode. It starts no native process. Identical byte bodies are stored once and restored separately at every indexed path and mode.

The restored work tree is `NEW_DIRECTORY/originals/work`. All actual commands and budgets are preserved in `materialization-process`, `cold-build-process` and the two test directories. For another independent run, use the unchanged public materializer with the original basis in `restored/frozen/original-paths/var/tmp/HeptaTorch-root-original35-NG-direct-v1/actual-v1/candidate/tools/current_runtime/source` and a new output directory. Then invoke the unchanged `restored/candidate/tools/current_runtime/build.py` with that generated source and archived toolchain, again into a new directory. The unchanged flatten/shape `execute.py` files under `restored/test-inputs/tests` accept the fresh binary, its full SHA256 and new output directories. All required bytes are inside this packet; historical absolute request paths are records, not assumed live dependencies.
