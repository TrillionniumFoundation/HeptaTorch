# Unified source: fresh build and machine readback

This checkpoint records an actual fresh 65-child build from the unified 110-member input and a separate actual complete 64-unit machine/stack readback. It also records successful installation and full byte readback of the Owner134 and adjoint relation modules needed by the forthcoming SOURCE run.

## Executed results

| Stage | Observed job | Result |
| --- | --- | --- |
| Unified 65 controls installation | 1a2c7e0a17e-49c7-24edc | PASS; all prepared controls materialized |
| Fresh original 65 build | 1a2c7e213db-49c7-24f28 | PASS; 64 newly compiled objects and one link; no object reuse |
| Machine controls installation | 1a2c7f406c8-49c7-252da | PASS; all 12 installed files match complete prepared Git blobs |
| Full machine/stack readback | 1a2c7f6322b-49c7-25351 | PASS; 64 units, 65 archived processes, all original 14 limits |
| Owner134/adjoint modules installation | 1a2c7efbde0-49c7-25205 | PASS; both complete modules re-read |

The unified source index is 43,277 bytes, SHA256 `378a4edbf142be415dad55f242911b434b07e23f1909cffab1797f8a9e910761`. The freshly produced native image is 16,773,120 bytes, SHA256 `da4398c12638f56a623281585abf013936be246b71ede9f756c9043ccace264d`. Every new object, the whole link payload, and the whole native image were compared to the recorded prior build. Equal bytes do not transfer earlier runtime qualification to the new input generation.

The 16,777,216-byte image cap retains 4,096 bytes of headroom. The complete machine proof recomputes a maximum stack path of 464,224 bytes and a required size of 468,320 bytes including 4,096 bytes of reserve. The sum of every function frame is 9,072,160 bytes; this is not the live path requirement. Source counts remain 4,470 functions, 44,359 blocks, 211,317 instructions, and 26,477 external call occurrences.

## Complete records

- [Fresh build report](../tools/current_runtime/r54_unified_supervised65_v1/actual/REPORT.json) and [root dependency review](../tools/current_runtime/r54_unified_supervised65_v1/actual/ROOT_REVIEW.json).
- [Full source relations](../tools/current_runtime/r54_unified_supervised65_v1/actual/SOURCE_RELATION.json) and [input readback](../tools/current_runtime/r54_unified_supervised65_v1/actual/SOURCE_READBACK.json).
- [Machine record directory](../tools/current_runtime/r54_unified_machine_v1) includes the complete compressed proof envelope, all seven original binary-read responses, its original H process records, and the root strict decompression check.
- [Owner/adjoint materialization report](../tools/current_runtime/r54_unified_owner134_modules_v1/actual/REPORT.json).

All original process output, EOF state, source relations, and failure-preserving installers are included. The complete actual supporting JSON records were transported losslessly and validated by size, SHA256, single-stream EOF, and full JSON decoding before Git publication.

## Remaining work

These passes cover compilation, complete machine inspection, and module installation. They do not execute the new application, complete SOURCE/model acceptance, or close the full PyTorch rewrite. The unified read-only replay and complete SOURCE installation/execution follow this checkpoint. The separate small-integer logical-not source repair and copy-gradient repairs require their own fresh builds and original native regressions. No original limit or test population was raised or reduced.
