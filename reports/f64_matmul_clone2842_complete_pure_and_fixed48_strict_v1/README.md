# Complete pure replay and fixed-reference qualification of clone AD2842

This additive package records real completed validation of source `c3e06d68c3e6622b010d370fb3e584ffb479e9b44e97af4db1bdde903494c02e` (9,464,852 bytes), ELF `da046f5cbf93a094c7b560013288537e1f1926e69540c07b32b624f128cfe309` (10,903,552 bytes), and the actual 55-unit cold-build identity. The original native observers and build are frozen separately in the parent source/native package at commit fb7d2136d382460e06bf2a8137ce85e01f9d3b16.

## Completed results

| Group | Original cases | Native frames | Full Owner endpoints replayed | Independent strict snapshot fields | Snapshot records | Backward calls |
|---|---:|---:|---:|---:|---:|---:|
| Base matmul AD48 | 48 | 3,224 | 6,448 | 7,350 | 525 | 144 |
| Matmul followed by two clones AD48 | 48 | 3,848 | 7,696 | 9,366 | 669 | 144 |

Both independent pure readers and both strict readers completed with exit 0. Every original case, original native frame, complete Owner endpoint, and recorded numerical/cleanup predicate was replayed using the unchanged Replay machinery and original native executor. The early pure audit rejects subprocess creation and Torch imports. Base replay reads 1,313 physical native files and 4,473,753,600 logical Owner bytes; tail replay reads 1,504 physical native files and 5,346,135,552 logical Owner bytes. These are replay uses, not claims of distinct physical Owner archives.

The strict readers compare all fourteen recorded Tensor fields, exact value/storage bytes, all gradient states across the three backward cycles, and terminal states against the actual fixed PyTorch reference. All 7,350 base and 9,366 tail field comparisons match. The tail reader additionally checks the matmul result before the tail and both clone outputs. Base uses the previously executed actual fixed48 reference (PID 644934) with identical complete input cases. Tail uses its separate actual reference (PID 806456), including two clone operations. No Torch reference or native numerical process was rerun by this qualification.

The original eleven provenance checks are independently recomputed from the complete recorded observations and frozen oracle expression. Original PID, full argv, cwd, flags, executable and source identities, complete custody of 17,467 private files and all 12,567 official wheel members, both complete before/after records, same-image pure-report inputs, and source inverses remain required. Exact relocation and reused-byte transport records distinguish copied recorded custody from a fresh current-private filesystem recheck.

## Preserved failure and exact correction

The first new pure version used the predecessor's 54-unit admission lock. The actual clone image has 55 units; both first attempts correctly exited 1 at cold-build admission before any case. Their full request, terminal receipt, stdout/stderr, report and source preflight remain in `authority/preserved-v1-admission-failures`. Version 2 changes only that fixed count from 54 to 55, with the complete version-1 source, inverse, and predecessor source retained. No native, Owner, value, comparison, audit, or cleanup predicate was weakened.

The four complete pure/strict JSON reports are losslessly gzip/base64 encoded. `complete-reports/manifest.json` records the exact original, gzip and encoded bytes. Process records and streams are original complete bytes. These sources and reports do not by themselves claim that every referenced raw native frame or Owner archive is embedded; a separate full physical capture preserves those originals. No prior-image qualification and no framework-wide PyTorch parity is asserted.
