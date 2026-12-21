# Whole-function headroom for the final complex-pair source

This component moves 129 complete HIA functions between the existing compilation units. It preserves the complete 12,047,916-byte runtime, all 3,774 core function bodies, every global ABI type and effect, both support units, the original toolchain, and all 14 original limits.

The input runtime is SHA256 `63b6b55e11de70a41d504d55fd6cbcefbf36c82855bdb208eb57077bbb4272af`. Its input manifest is `634abca94cc0fa4439d0fecf3ab584979c1f7a9e6b29ddb1c83d613e6603dec2`. The output runtime has the same bytes. The output manifest is `bfa132aeb2529c7252990266d859f765e28b065289f7e562934b9a2d7aff098c`.

## Reproduce the source partition

From a checkout, run:

```sh
python3 -I -S -B tools/current_runtime/whole_function_headroom_v1/verify.py --output /tmp/heptatorch-headroom-source-replay
```

Use a fresh output path. The package contains the complete fixed baseline runtime, all 31 input units, the original builder and stack inspector, the complete census, the placement, and the expected source products. No old host directory or manually supplied baseline is needed. An optional `--basis-candidate PATH` accepts another copy only after checking every one of the 35 complete source/tool files against the fixed input bytes.

The entry restores all selected records with their modes and new physical identities, runs the original source checker through `materialize.py`, executes all 10 original negative controls, and compares all 35 produced candidate files. It also compares the complete unit inverse, function census, movement list, original manifest, new manifest, every control refusal, and every counterexample artifact hash.

The generated candidate is under `OUTPUT/materialized/candidate`. This entry checks and reconstructs source; it does not execute the compiler, native tensor program, or Torch.

## Capacity results

The final source already contained the complex-pair semantic changes before partitioning. The placement changes only unit ownership and the resulting import/export envelopes.

| Quantity | Before this placement | After this placement | Original ceiling |
| --- | ---: | ---: | ---: |
| Core functions | 3,774 | 3,774 | Original per-unit signature limit applies |
| Compilation units | 31 | 31 | 64 objects |
| Unit 01 instructions | 8,191 | 7,788 | 8,192 |
| Unit 07 blocks | 2,555 | 2,396 | 2,560 |
| Maximum signatures per unit | 256 | 244 | 256 |
| Maximum instructions per unit | 8,191 | 7,799 | 8,192 |
| Maximum blocks per unit | 2,555 | 2,397 | 2,560 |
| External calls | 31,475 | 31,716 | 32,768 |

The extra 241 external calls buy local capacity. There remain 1,052 external-call slots. Actual cold compilation measured a maximum object size of 862,096 bytes, leaving 186,480 bytes below the unchanged 1,048,576-byte object ceiling. The original full stack inspector measured a maximum path of 362,544 bytes and a total requirement including reserve of 366,640 bytes.

One complete cold build produced a 13,971,456-byte image with SHA256 `1d59ffe3ec4d11ca260bb3942050e2697b7c61c537f2b4831a116eb25ccdb9f9`. All 32 compiler/linker processes and all 66 complete source/object/link/image products were read back; all 31 original object inspections and the full stack calculation passed. This source packet includes the complete reports but does not include the native image, objects, or all raw cold-process products. Their full custody is a separate evidence deliverable.

## Exact preservation and controls

`materialize.py` reconstructs each whole function from the fixed runtime. It recomputes imports from the actual call sites, preserves exact signatures and effects, checks unique providers and the complete module DAG through the unchanged builder, and verifies that each core function occurs exactly once. It reconstructs every original unit byte for byte from stored envelopes plus the output function bodies and reconstructs the complete original manifest.

The negative controls cover a changed function body, changed external signature, missing called declaration, missing whole body, module cycle, changed pinned support source, missing placement, unknown placement target, increased limit, and wrong runtime identity. None of these checks is removed or changed to a warning.

The planner's object sizes were estimates, not admissions. The two upstream changes relative to the older `01457` source had no current native objects before this one combined cold. Their frames were therefore freshly measured: `complex_tensor_pair_operation_v1` uses 3,680 bytes, and `complex_scalar_binary_forward_v1` uses 7,488 bytes. The older measurements were retained only as labelled planning inputs. The fresh inspector and original ceilings determine acceptance.

## Scope and remaining work

This component establishes exact source reconstruction and the observed single-cold capacity result. It does not grant strict paired-build, source33, original35, global owner, default-runtime, or full PyTorch-rewrite qualification.

The independent numeric thread reported 640/640 forward comparisons on this image, while the frozen refusal population remained 40/48: eight rank-5 requests returned status 7 instead of the frozen status 5. That combined finite run therefore remains FAIL. Those functional records belong to the numeric packet; this source packet does not turn that result into a pass or adjust its expectations.

See `CUSTODY.md` for the retained preparation failures, recording corrections, and the boundary of this source packet.
