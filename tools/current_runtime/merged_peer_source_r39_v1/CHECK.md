# Merged source: one cold build and original finite qualification

This entry reconstructs the fixed merged runtime from the scientific bootstrap, compiles all 35 native objects once, links once, inspects the actual ELF objects, and executes the original finite memory-format, Saved/version, warning, and protocol observations against that newly built image.

The implementation is check.py. Its separate CHECK_INPUTS.json binds 123 execution files. The source carrier's INPUTS.json and existing assets retain their contracts. Neither the default runtime nor the default client is overwritten.

## Run

Use Linux and Python 3.12. From the repository root:

~~~sh
python3.12 -I -S -B tools/current_runtime/merged_peer_source_r39_v1/check.py \
  --archive /absolute/path/scientific-atoms.tar.xz \
  --output /absolute/path/new-merged-qualification
~~~

The output must be absolute, absent, outside the repository, and have an existing parent. The entry enforces ordinary-file and link checks. Optimized Python is rejected. The fixed bootstrap archive has 37,604,812 bytes and SHA-256 f8b544963efb61fe722b458a4f8adade273732c2792da4524e3dbd80cb51c642.

The source builder also supports the corresponding fixed packet through --packet /absolute/path, mutually exclusive with --archive. The recorded run exercised the archive route. The default per-phase timeout is 600 seconds; the recorded run used --timeout 240. This entry has no build-reuse option.

## Execution and integrity checks

1. Validate the 123-file dependency index, thirteen frontend modules, original encoded fixtures, source contracts, and fourteen original limits.
2. Run the established grad-owned source-only builder and its six source phases. Apply the no-grad F32 fill and gradient-layout-warning increments to recover the exact warning predecessor.
3. Apply the merged whole-function carrier forward and with --reverse. Require all 39 forward files and 38 inverse files, complete source checks, and byte-for-byte restoration of the generated predecessor.
4. Compile 35 merged objects and link once with the fixed bootstrap toolchain. Compare every object and link request with the fixed expected products.
5. Inspect actual ELF relocations: 32,688 external calls and 80 entries of remaining capacity. All fourteen limits remain unchanged.
6. Execute the original memory2080 and Saved/version fill34 cases, compare every frozen semantic field and type, then replay all saved request/response frames.
7. Execute the original warning16 cases in fresh Python processes, preserving same-process grouping for cross-session once cases. Run all fourteen declaration-based opcode 60133 controls.

Every supervised phase retains its exact request, terminal, stdout and stderr. Acceptance checks the actual argv, timeout, empty PATH, no-retry policy, exit state, and cleanup receipts. Accepted result trees are bound immediately, then rechecked for complete bytes, all nine physical metadata fields, and membership before PASS. The merged forward, inverse and ELF trees receive the same final checks. The ELF request itself is bound and compared with the executed configuration.

## Fixed population

| Group | Cases | Semantic fields | Native sessions | Frames | Commands |
| --- | ---: | ---: | ---: | ---: | ---: |
| Memory formats and clone | 2,080 | 350,235 | 2,080 | 141,378 | 187,688 |
| Saved/version fill | 34 | 6,182 | 34 | 3,014 | 3,886 |
| Gradient-layout warnings | 16 | 2,339 | 19 | 1,017 | 1,263 |
| Opcode 60133 protocol | 14 | Declared protocol checks | 1 | 109 | 12,028 |
| Total | 2,130 numerical + 14 protocol | 358,756 | 2,134 | 145,518 | 204,865 |

All 2,114 memory/fill cases receive complete saved-frame replay. The compressed assets decode to the exact thirteen original files, totaling 12,473,567 bytes. No reference values, observer fields, comparison rules, or expected exception/warning observations are regenerated.

## Fixed products and frontend

| Product | Bytes | SHA-256 |
| --- | ---: | --- |
| Native image | 14,630,912 | 35d6005cf0163347e53801c0dbc48d45385846707aaae297c79f50c3c3ed558e |
| Runtime source | 12,717,530 | 73e0bcbfb5dc6e284f9091f319f6932e5e02d884ea6b8426a42fb3f8cb271586 |
| Source manifest | 7,725 | a5cd0036b31c97489f64bfdcb503442ab29800e65aee462901c20ff8b238651c |
| Link request | 18,098,772 | 0864eb887c6867c4de92d8cab792c55271975e8bbc33a58bef6700775168941b |

The source contains 3,889 core functions in 35 units, 39,898 blocks, 178,766 instructions, and 3,900 global exports. The thirteen client modules are bound by frontend-contract.json. Tensor is 72,753 bytes, SHA-256 44b9f69360ef960868a2233beb43fc1ea4f0125f3b67dc5ca4504dcbfdbf3aa4, including the callback-safe warning fix. This run actually executes that frontend; it transfers no qualification from the older warning image or isolated callback controls. Later F32 exception mapping, F64 no-grad/view, and alpha work are outside this fixed entry.

## Recorded fresh result and retained history

fresh_qualification_v1/qualification.json records 36 actual compiler/linker processes and all original 2,130 numerical plus fourteen protocol cases passing. The terminal and stream records confirm durable success and both EOFs. The final census covers 12,869 accepted result files in 24 trees and 82 source/ELF files in three trees.

Compact public receipts bind the original full report, result ledgers, phase records and large native traces in the isolated output directory. They do not replace those originals. The separate reuse_qualification_v1 archive records the earlier independent reused-build run, whose fresh compiler count is zero.

The first attempted fresh entry used the wrong ELF adapter filename and argument interface and stopped before numerical execution. Its original job, stderr, terminal and report remain preserved; fresh_qualification_v1/retained-failure-v1.json records that failure. The corrected entry rebuilt all 35 objects and linked again before this passing run. The exact source patch and preparation reports preserve the correction and full inverse.

This is finite qualification of the declared merged source and fixed frontend. The entry does not execute Torch or establish production-oracle installation qualification. All seventeen global gates remain HOLD and full_pytorch_rewrite_complete remains false.
