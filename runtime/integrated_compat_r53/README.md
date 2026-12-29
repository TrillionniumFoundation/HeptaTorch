# R53 integrated native source package

This package binds one complete 110-file source tree to a fresh HIA executable
and the passing 842-case fixed integration population. It combines native
gradient-state and owner repairs, F32 multi-axis sum, SGD/Adam/AdamW interfaces,
typed WeakTensor/StrongHold ownership, complex rank-N and page-cursor support,
and the two native Parameter cast repairs.

## Exact source and native result

| Item | Current result |
| --- | --- |
| Source population | 82 HIA/build files and two complete 14-file clients |
| Complete source payload | 32,954,690 bytes |
| Aggregate HIA | 4,463 functions, 44,229 blocks, 211,650 instructions |
| Composition index | `6ca4eb49ca8245fd5a1c7c22095b808cc4e7f361f65095f22b6f5eae890515f5` |
| Native ELF | `b7c2cf460eacb4fdfdcc75809bb54c5baf2a268bb0eba57a14f989700c9818b6` |
| Actual fresh construction | All 64 compiler children and the linker pass; no object reuse |
| Image size | 16,764,928 bytes; 12,288 bytes below the original 16-MiB limit |
| Maximum stack path | 465,440 bytes; 469,536 bytes including the original reserve |
| Complete fixed integration | 842/842; 866 clean native processes; 91,097 frame pairs |

`SOURCE.tar.xz` is 2,573,448 bytes, SHA-256
`7495b25395c0e49b6da2a3f659372f0fe385d8a0bf17bf58c56dee56d87f4241`.
The unchanged original `r50.py` loader has restored every member, and all 110
restored files were independently reread. `SOURCE_INDEX.json` is the loader's
complete member index; `COMPOSITION_INDEX.json` retains the separate original
composition identity. Neither index is substituted for the other.

The complete independent machine reader reconstructs the actual linked ELF
byte for byte, including its full startup prefix, all 26,478 relocations and
all 64 object layouts. It verifies all 8,330 stack nodes, 28,110 edges and every
function's stack path. The original fourteen limits remain unchanged.

## Reproduction

Use Python 3.12 or later. The source/native output must be fresh; machine and
test results have separate fresh directories.

```sh
make r53-integrated-native HT_R53_INTEGRATED_OUTPUT=/tmp/heptatorch-r53-native
make r53-integrated-machine HT_R53_INTEGRATED_OUTPUT=/tmp/heptatorch-r53-native HT_R53_INTEGRATED_TEST_OUTPUT=/tmp/heptatorch-r53-tests
make r53-integrated-test HT_R53_INTEGRATED_OUTPUT=/tmp/heptatorch-r53-native HT_R53_INTEGRATED_TEST_OUTPUT=/tmp/heptatorch-r53-tests
```

The executable is `/tmp/heptatorch-r53-native/native/heptatorch`. Set
`HT_R53_INTEGRATED_PYTHON` when the required Python has a different command name.
`make r53-integrated-source` restores and verifies source only, using its own
fresh `HT_R53_INTEGRATED_OUTPUT`.

The GitHub workflow performs actual-report adapter controls, fresh 64+1 native
construction, complete machine readback, and all 842 original cases through the
corrected v3 entry. Its artifact preserves native objects and link products,
all complete test records, adapter controls and machine readback. Local entry
checks and observed GitHub Actions outcomes are recorded separately.

## Fixed native populations

| Population | Client 14 | Canonical client 14 | Total |
| --- | ---: | ---: | ---: |
| F32 multi-axis sum | 76/76 | 76/76 | 152/152 |
| Gradient state | 160/160 | 160/160 | 320/320 |
| SGD / Adam / AdamW | 92/92 | 92/92 | 184/184 |
| Page cursor with independent replay | 12/12 | 12/12 | 24/24 |
| Typed ownership | 38/38 | 38/38 | 76/76 |
| Floating Parameter | 33/33 | 33/33 | 66/66 |
| Gradient clear | 6/6 | 6/6 | 12/12 |
| Shared gradient | 4/4 | 4/4 | 8/8 |
| **Total** | **421/421** | **421/421** | **842/842** |

The original v2 842 controller completed every group but retained an aggregate
status-adapter defect: it expected `PASS` from the successful 680 child, whose
exact success token is `PASS_FINITE_INTEGRATED_QUALIFICATION`. Its original
`FAIL` aggregate and all raw records remain unchanged. The separately pinned
v3 reader checked every original group, process and frame and returned 842/842.
All 6,215 original record files, totaling 62,293,526 bytes, remained unchanged.
This successful readback starts no new native process. The v3 fresh-run entry
has the same frozen original cases and corrected status adaptation.

`QUALIFICATION_CUSTODY.json` binds both the preserved aggregate and successful
complete readback. `COLD_BUILD.json`, `SOURCE_COLD_READBACK.json`,
`PORTABLE_RESTORE.json` and `PACKAGE_REPORT.json` retain the distinct construction,
machine and source-restoration results.

## Source lineage and retained failures

The source passes through the reversible original R53 integration, typed-owner
increment, complete complex composition, 18 equivalent forwarding reductions,
and two Parameter replacements. Complete inverses retain the preceding 110
files. The forwarding changes remove 29,679 emitted text bytes across their
eight units, as measured on actual objects; their complete source equivalence
checks and call-graph checks are retained separately.

The earlier `f2b4a1a5…` integration's 672/680 result, the typed image's original
29/33 Parameter results, the missing-SSA compilation failure, and the subsequent
image-capacity link refusal remain in their committed source and execution
records. The new results belong to this exact source/client/image combination.

The current finite population and machine checks support continued integration.
Complete SOURCE semantic admission, the original 3,043-case qualification and
the 17 full PyTorch subsystem contracts have separate acceptance gates.

The [complete original capture and independent reviews](../../validation/integrated_highcomplex_review_r53_v1/README.md) retain all 6,215 native execution files in a fully decoded and rehashed archive, alongside the original failed aggregate and its correction.
