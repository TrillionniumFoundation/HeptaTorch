# Original Module lifecycle population on the unified R54 image

The unchanged Module v2 qualification completed **294/374** cases on the unified
R54 image. Each client passed **147/187**. The original qualifier and both child
runners returned exit code **1**, and their `FAIL` reports remain intact.

This record contains **374 actual native transports** and **24,396 complete
request/response frame pairs**. Every native transport stopped with exit code 0,
clean EOF, empty stderr, no retry, and the same executable before and after the
case. There were no aborted transports. This execution did not perform independent
native replay. A clean transport is distinct from a passing lifecycle assertion.

## Exact inputs

| Input | SHA-256 | Bytes |
| --- | --- | ---: |
| Unified source110 index | `2c09dfcb6810f219cc2f601c61cc36bfee7dedd26a78875dec8ab3f3a74a118e` | 22,935 |
| Unified native ELF | `61272971de830762f424adc92c2577bbdff4dd46ee1946c980ba29eab15b5744` | 16,777,216 |
| Original 64+1 build report | `6a3638b4dc4c8ffcbb3ba3c98cec69a4b3c611736653453c574a8051cf938b94` | 106,268 |
| Original Module v2 frozen inputs | `39f4399805f2e93e84e76f58cd5011a01dd8c0f8d02d91ed1195cd24b08cfa3b` | 5,031 |
| Original fixed 187-case plan | `35a00fce492e1eea8978568918cee16b6f2d88b58682472683d93857cc793e33` | 31,127 |

The qualifier bound all 110 source/client files, all 65 original build processes,
the complete object and tool inputs, and the original fourteen limits. Its fields
`original_native_build_reused: true` and `new_cold_build_performed: false` describe
the qualification process reusing the explicitly supplied **new unified cold
build**. They do not identify the old b7 image as the executed binary. The ELF is
at the original 16 MiB limit, with no remaining image capacity.

## Comparison with the published complete captures

| Earlier complete execution | Earlier passed | Unified passed | Gains | Regressions |
| --- | ---: | ---: | ---: | ---: |
| Original corrected v2 baseline, both clients | 176/374 | 294/374 | 118 | 0 |
| Published Module client fix, both clients | 210/374 | 294/374 | 84 | 0 |

The 42 additional passes per client are eight F32 high-rank bound-gradient cases,
sixteen F64 bound-gradient cases, eight Half bound-gradient cases, eight BF16
bound-gradient cases, and the two low-rank F64 tracked-gradient cases. Their
original assertions include caller-held gradients, shared Parameters, repeated
clears, storage expiry, version counts, and subsequent native operations.

The comparison uses identical complete fixed plans from the original published
archive. The unified candidate also contains the exact-span and SGD components;
this record does not present the before/after comparison as isolation of a single
component's effect. Every earlier failed capture remains in the earlier archive.

## Remaining failures

The remaining **40 cases per client** return native status 7:

- 32 bound-gradient cases cannot construct Half/BF16 rank-5 or rank-64 Parameters.
- Four missing-gradient cases cannot construct Half/BF16 rank-5 Parameters.
- Four cases cannot bind a tracked F32/F64 rank-5 gradient to its Parameter.

These failures occur before the relevant Module clearing operation. The original
expectations have not been changed. This is a finite Module lifecycle result, not
full Module, SOURCE, full3043, or complete PyTorch qualification.

## Complete evidence and readback

`COMPLETE_CAPTURES.tar.xz` contains all **2,700 files / 17,916,862 uncompressed
bytes**, including every raw transport, per-case report, original runner output,
frozen dependency, execution input receipt, both selected complete clients, source
index, build report, and the collector. The archive's SHA-256 is
`ab7dd60a087c1118c610f628aa8eab4051cf278d1dfd5b00622aab506d1f8912` (408,900 bytes).

`INVENTORY.json.gz` records each member's exact size and hash.
`COMPARISON.json.gz` preserves every gain, regression, unchanged pass, and remaining
failure against both historical complete executions. `RESULTS.json.gz` retains all
374 case definitions, observations and original errors; `TRANSPORTS.json.gz`
counts every actual transport, including the failed cases.

`collect.py` only reads completed records. It rechecks all 24,396 frame pairs with
the unchanged frozen frame reader, verifies the complete original inputs, decodes
and verifies every archive member, and checks that the source captures remain
unchanged. Its `PASS_READ_ONLY_CAPTURE_CUSTODY` status applies to custody only; the
original qualification remains `FAIL`. `NATIVE_EXECUTION.json` preserves the actual
durable job's exit and complete output. `COLLECTION_PROCESS.json` preserves the
separate read-only collector's process terminal.
