# Mish F32 verified version 2

**Status: PASS_MISH_BOUNDED_F32_COMPLETE_QUALIFICATION.** Both actual native producer and complete pure reader exited with code 0. The failed version 1 remains unchanged and is explicitly marked FAIL.

| Gate | Actual result |
| --- | --- |
| Complete source inverse | Exact 1,034 → 1,027 ancestry and inherited original-source chain |
| Corrupted source controls | All 25 altered candidates rejected by both production source readers: 50 refusals |
| Independent cold builds | Both complete builds PASS; 22 units, 46 native tool processes; identical complete ELF bytes |
| Main matrix | 2,632 / 2,632 cases, including 1,320 first backwards and 1,184 direct-leaf cases |
| Lifecycle and dtype controls | 26 / 26, including same-view SavedTensor recovery and old-target rejection after refresh |
| Real allocation failure | Actual address-space exhaustion returned status 3 with complete Owner rollback; restored limits and successful forward/backward recovery |
| Reference provenance | All original 11 checks and all 12,567 installed wheel members verified before and after |
| Pure replay | 167 native processes; 44,853 frames; 48 refusal frames; all original predicates repeated |
| Physical Owner evidence | 15,252 complete files; 10,662,387,888 uncompressed bytes |
| Replay numerical counters | Exactly equal to the complete native producer counters; 336,942 compared F32 words |

The native report is `1ccaddd81dc48397f8d60b68885a28d213dc33c2190b19026722f41b1be5cd83`; the pure reader report is `b02fbd5ccb65c79bbbf1d29c08d9e25ed5ac874c14e149da900ebbf6bbc7c3e2`; the terminal coordinator is `8744a297fc1f87f674a137f3b85982c82f8312113bb6555bf0a3884c927c4ed5`.

Cold build report identities are `7fee8a89e7e69167ef4415e6a2b4ba7df1b8eb5c025496f302acd02b19cb790d` and `afff7a1c1d391ae52da86591b45e64f0995cbb1c493210b06512d8120e8ed322`. Source and native identities are recorded in README and the sealed source contract.

Version 1's failure was a real graph-history ordering error, not a numerical tolerance mismatch. The repaired HIA forward invokes the existing native view refresh before reading metadata and allocating the output. No public metadata is synthesized to hide that failure. The native numerical functions and complete main-case matrix remain byte-identical to version 1.

The complete source/report/log bundle contains 66 original files and 24,119,483 payload bytes. Its compressed identity is `3df1e98796f0df721f1368f8a8081248efcaf061f13d0446fbcd82a9dfe27915`, 2,383,624 bytes. Every member was decompressed and matched by complete bytes and mode. This bundle contains full reports and manifests; it is not the full raw producer archive. The separate raw archive retains both failed and successful runs, all physical Owner archives and all full request/response streams. Transport of that archive is recorded separately and is not implied by publishing a manifest.

The original execution directories remain `/home/qq/heptatorch-work/20261210-96be4b2d/mish-native-v1` and `/home/qq/heptatorch-work/20261210-96be4b2d/mish-native-v2`. This result does not transfer to a later combined runtime and does not close the full PyTorch rewrite.
