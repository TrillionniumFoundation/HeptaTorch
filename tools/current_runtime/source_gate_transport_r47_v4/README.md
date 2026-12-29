# SOURCE transport v4: lower recorded memory, deadline still open

The complete original SOURCE run **timed out** under its unchanged 180-second / 2-GiB cgroup contract. This package preserves the failed run, the exact transport changes, complete control closure, and a separately completed profile of the unchanged Owner callable. `full_SOURCE_admission` remains `null`. These historical c6d8 inputs are not the later complex32 candidate.

## Actual result

The durable desktop job `1a2bf9bdbd4-49c7-fcb4` exited 1. The original supervisor recorded 180.52146985699073 seconds, `observation_check=true`, `supervisor_timeout=false`, and no supervisor error. The observed systemd unit ended with `Result=timeout`, `ExecMainCode=2`, `ExecMainStatus=15`, `MemoryMax=2147483648`, and `RuntimeMaxUSec=3min`.

SOURCE entered the original Owner callable at 102.688462200 seconds and did not return from it before the deadline. The original query groups, three-group child, graph group, and recorded binding prelude completed, but the final SOURCE collection and index did not. Separate successful components must not be combined into a SOURCE pass.

| Measurement | Earlier v3 | Transport v4-r2 |
| --- | ---: | ---: |
| Full SOURCE supervisor wall seconds | 180.863875770 | 180.521469857 |
| Original Owner start, seconds from SOURCE start | 102.009120219 | 102.688462200 |
| Query child wall seconds | 99.550355788 | 87.205813792 |
| Query child CPU seconds | 48.816131443 | 58.559506348 |
| Recorded query-child cgroup peak bytes | 2,047,410,176 | 1,739,571,200 |

The memory figures are child-recorded cgroup snapshots. They are not a separately observed terminal peak of the later parent process. The v4 query and three-group snapshots reported no OOM events. The recorded peak decreased by 307,838,976 bytes; the time limit remains unresolved.

## Changes and preserved checks

`PREPARE.py` starts from the pinned 78-file v3 control closure and applies 19 reversible edits. The actual v4-r2 closure is under `controls/`; its manifest covers all 80 other members. The compressed inverse records complete old/new text, offsets, and byte identities.

The changes retain all 365 original `need` assertions and add two lifetime checks:

1. Canonical JSON is written through `StringIO` and the same JSON encoder settings. Complete parse/encode round-trip comparisons still execute.
2. After the physical child has durably published its complete return, its seven temporary context fields are restored to their original top-level identities. The unchanged subsequent query callable does not consume that temporary gate context.
3. The parent saves the exact original complete physical proof before semantic model forks, then releases its unused SSA, declaration, and CFG working fields. The later result dictionary refers to the already verified proof identity.
4. Fresh paths, the original strict unit-name convention, and dependent module identities are updated.

There are no HIA source changes, model result caches, extra worker processes, population reductions, relaxed limits, or changes to the original supervisor/postchecker. All original 14 limits, complete SSA/CFG checks, five model populations, query cases, and original model callables remain required. `VERIFY_DEPENDENCIES.py` checks the exact changed lifetime/order relationships and unchanged callable ASTs; its report is `records/DEPENDENCY_REVIEW.json`.

The first launch attempt was rejected by the unchanged supervisor before SOURCE started because the proposed unit name did not satisfy its fixed naming rule. `records/attempt-v1/` retains that failed attempt. The corrected r2 uses a fresh output directory and conforms to the original guard.

## Exact-byte evidence

The complete physical return is 46,926,677 bytes with SHA-256 `088dbc52103b6ade9b1364cad0335a6d7596fae79d5a16f226053d109b4626ca`, identical to v3. The early complete physical proof decompresses to 44,232,444 bytes with SHA-256 `39e3a0b1bb93ad58ba922dbca6e663726849b2bca65e5f614b472bf2f2da968e`. A postrun reconstruction compared both its JSON value and every canonical decoded byte with the unchanged original proof expression.

The separate serialization experiment in `records/serialization/` compares both complete encodings and both full parse/encode round trips. Peak RSS changed from 563,528 to 464,028 KiB. CPU time did not materially improve in that experiment. It is a transport measurement under a separate address-space limit, not a SOURCE qualification.

## Completed standalone Owner profile

`records/owner-profile-v1/` contains the executed controller, launch/status/log receipts, complete report, and complete compressed model result. It executes the pinned original `OWNER_MODEL.py` and original VM on the exact Owner baseline/specification extracted from the failed SOURCE run. Inputs were checked again after execution.

The original callable completed in **95.399371297 seconds wall / 95.271498680 seconds CPU**, with 4,763 samples collected at a 0.02 CPU-second interval in that process only. Its complete decoded result is 2,956,006 bytes, SHA-256 `1bae00715b3ae2b220e4d008f99696d649a3fb670395a84369251b00276657de`.

| HIA leaf function | Samples |
| --- | ---: |
| `complex_ad_reference_counts_r46_v1` | 891 |
| `complex_ad_dense_header_r46_v1` | 748 |
| `complex_ad_binding_count_r46_v1` | 576 |
| `graph_collect_since` | 381 |
| `getw` | 334 |

The first three functions account for 2,215 samples, approximately 46.5% of all samples. Python `re.fullmatch` accounts for 1,247 samples, approximately 26.2%. These categories describe different stack levels and must not be added together.

SOURCE had only 77.311537800 seconds remaining when Owner began. At the independently profiled speed, Owner alone would exceed that window by about 18.1 seconds, before final postchecks. This is a diagnostic estimate, not a measured paired speed comparison. The handler CPU counter reported zero, which does not establish zero sampling overhead. This profile used its own observed 2-GiB POSIX address-space limit and 180-second alarm, outside the failed shared SOURCE cgroup. It establishes only the standalone original Owner callable result.

## Records and reproduction

Actual SOURCE records are in `validation/r47-source-transport-39d4e389-v4-r2`. Its README identifies complete local records and four larger artifacts retained on the connected desktop. `PUBLICATION.json` states the qualification boundary; each root `MANIFEST.json` binds every local member except itself.

The remote executed tree is `/home/qian-qi/HeptaTorch-work/r47-source-transport-39d4e389-v4-r2`. The original v3 controls are `/home/qian-qi/HeptaTorch-work/r47-f32-view-owned-graph-precision-v1/source-c6d8-controls-v3`. Exact launch commands, paths, environment settings, observed limits, and failures are in the durable receipts. Reproduction must use fresh output paths and preserve the original unit naming guard and original resource contract.
