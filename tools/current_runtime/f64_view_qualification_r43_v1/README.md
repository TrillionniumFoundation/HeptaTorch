# Original F64 view and explicit protocol qualification on R43

The final shared runtime is SHA-256 `0e8b4039224e1e887e9ddeb027fedb8d6f65ef5e0d0244f2ed6b15aedc09f644`; its cold native image is `b2f3dfcfa10eb8e68f4b755a5bc994364dfafdc0a95fe8baccf9c9755702eb5c`. Every result in this package uses those exact bytes.

## Results and scope

The unchanged original F64 view observers executed all **1,175 native sessions**: **1,174 passed and one failed**. All 1,124 tensor cases, 44 owner controls, three alias chains and three allocation controls passed. The original run recorded 55,508 frames, 391,712 checks, 30,166 owner reads and six mapping reads. An independent process replayed the original raw files and reproduced **all 1,175 complete result dictionaries exactly**.

The remaining original failure is `packet-controls`, at its historical requirement that direct Half/BF16 views return status 7. The final image accepts that operation. The original request, assertion, failure, traceback and raw bytes remain preserved. The original suite is still recorded as failed.

The separate frozen **19-slot protocol migration** passed on this same image, including 102 frames, 728 checks, 87 owner snapshots, four mapping snapshots and exact full-dictionary replay. Its explicit partition remains:

| Outcome | Slots |
| --- | ---: |
| Original refusals preserved | 14 |
| Registered convolution dtype refusals, status 7 | 2 |
| Half and BF16 direct-view acceptances | 2 |
| F64 requires-grad typed-factory acceptance | 1 |

These are five explicit changed outcomes. Their positive controls compare frozen actual Torch values, complete metadata, all 84 descriptor words, all eight ownership inventories, shared Storage/Version behavior, mutations, public-handle revocation, release and rollback. They do not relabel the old refusal as a passing original test.

`run_original.py` binds the current source and image and calls the unchanged complete `references` and `execute_plan` functions, together with unchanged original fixture and observer modules. It does not invoke or claim to satisfy the obsolete complete800 source profile. `protocol19/BINDING.json` records a complete byte inverse of the three product/path bindings applied to the existing protocol controller; its comparison, ownership, lifetime, mapping and error predicates remain unchanged. Source33 admission, original35 qualification, default promotion and the full PyTorch rewrite remain outside this result.

## Strict reference recovery

The historical reference observations and process records survived, but a recorded cleanup had retired the official wheel and 161 ELF files used by the original custody reader. The first strict read failed on the missing wheel and is retained in the evidence archive.

The exact original official Torch wheel was downloaded again: 209,530,490 bytes, SHA-256 `0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3`. `restore_reference_files.py` checked every missing file against the independent retirement proof and the corresponding official wheel member before restoring it. All 162 missing paths were restored. The bytes and physical identities of 12,407 surviving source/metadata files stayed unchanged; the original retirement record was retained. Newly restored files do not claim their historical inode identities.

The original and companion strict custody readers then passed again, including the original eleven provenance checks. This qualification reuses their historical actual Torch observations and does **not** claim a new Torch execution.

## Complete fresh native evidence

`SUMMARY.json` and `ARCHIVE.json` bind the results and complete archive. `complete-native-evidence.tar.xz` contains all fresh native/replay output files, original failure evidence, protocol19 output, supporting controllers and process authority records. It represents 17,654 original paths and 104,229,516 payload bytes through 12,103 unique content blobs. Every blob and every original path was read back and verified. Frozen reference installations and source namespaces remain external dependencies, with their exact identities retained in the complete reports.

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| Complete native evidence archive | 16,092,532 | `791467238896a72ed807a4bc24f7cedd36751750b82c469427e7b1ef5213a4d2` |
| Uncompressed member index | 3,801,526 | `d57a0e320bdddcd0117cff579e2c983d01f9fb29ccb776708d10ee0f476e9f7a` |
| Original1175 execution report | 7,983,609 | `49a4c8fc94ba764ec5e1aa19a58ce0a75f794418ad733a507f7bbfd4b2edc4c2` |
| Independent1175 replay report | 15,399,864 | `db1870b05687bcb1ef10d3fae24c0cca8af027b39143bb60690a0b87da1f0577` |
| Separate protocol19 report | 11,673,004 | `d569cc48caae0d43eb744843cf9edcaffe3fafb7cb07ae383167d7db4c510751` |

Verify every archived payload without executing native or Torch code:

```bash
python3 -I -S -B restore_evidence.py \
  --archive complete-native-evidence.tar.xz \
  --sha256 791467238896a72ed807a4bc24f7cedd36751750b82c469427e7b1ef5213a4d2
```

Add `--output /absolute/new-directory` to restore all original paths as independent regular files. Content aliases are copied to independent files, preserving the single-link requirement of the original readers.

## Execution identities

All work ran on the configured `ai395` host, under `/home/qq/heptatorch-r43-b2f3-original1175-9990`.

| Operation | Durable job |
| --- | --- |
| Exact custody restoration | `1a2a1e35561-d253-113c8` |
| Original1175 native execution | `1a2a1e47320-d253-113e7` |
| Independent1175 replay | `1a2a1e6d513-d253-1143a` |
| Protocol19 native and replay | `1a2a1e6cdac-d253-11437` |
| Complete archive/readback | `1a2a1ea6784-d253-114b6` |

All five processes returned exit 0 with complete durable stdout/stderr. The native execution controller preserves the original failed test result in its report; its successful process termination does not turn that failed test into a pass.
