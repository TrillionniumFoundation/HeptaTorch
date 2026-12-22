# Complete merged HIA source carrier

This package reconstructs the merged F32 gradient-state and F64 owned-view/broadcast source from the qualified warning baseline. It carries complete changed function bodies and an exact ordered module layout, so the aggregate source and every compilation unit can be reproduced and reversed byte for byte.

## Source and build identity

| Property | Warning baseline | Merged source |
| --- | ---: | ---: |
| Runtime source bytes | 12,670,924 | 12,717,530 |
| Runtime functions | 3,884 | 3,889 |
| Blocks | 39,813 | 39,898 |
| Instructions | 178,262 | 178,766 |
| Global exports | 3,895 | 3,900 |
| Compilation units, including support units | 34 | 35 |

The baseline runtime SHA-256 is `04ec01b52323a926099945184e20ecd4f8d20455b006c83996b9ed1aabdaef57`. The complete input identities are in `INPUTS.json` and `base-manifest.json`. The merged runtime SHA-256 is:

```text
73e0bcbfb5dc6e284f9091f319f6932e5e02d884ea6b8426a42fb3f8cb271586
```

`SOURCE_DELTA.json` records 36 whole-function changes: 21 modifications, 10 additions and 5 removals. `LAYOUT.json` records the ordered aggregate, unit definitions, imports and exports. The two manifests bind every source file. Support-unit bytes remain unchanged.

## Reconstruct and reverse

First produce the qualified warning source using the [warning qualification entry point](../gradient_layout_warning_r39_v1/CHECK.md). Supply the repository root containing `tools/current_runtime/source`, the pinned `tools/current_runtime/build.py`, and `tools/stack_budget/inspect_stack.py`.

Both output directories below must be absent and separate from their input trees:

```sh
python3.12 -I -S -B tools/current_runtime/merged_peer_source_r39_v1/apply.py \
  --basis /absolute/qualified-warning-source \
  --output /absolute/merged-source

python3.12 -I -S -B tools/current_runtime/merged_peer_source_r39_v1/apply.py \
  --basis /absolute/merged-source \
  --output /absolute/restored-warning-source \
  --reverse
```

The executable index is `INPUTS.json`. The runner checks its exact asset set, complete byte commitments, single-link regular files, symlink-free paths and all nine physical identity fields. It validates both the current and reconstructed complete source with the pinned builder, including module dependencies, signatures, exported providers, body coverage and the original limits. Outputs use exclusive creation and full readback. Each direction writes `APPLY_REPORT.json`.

## Recorded qualification

`qualification.json` records a completed forward-and-inverse run. All 39 forward output files exactly matched the merged source; all 38 inverse output files exactly matched the warning baseline. The two supervised phases completed with exit zero, unchanged input/output identities, stable tree membership and complete child cleanup. The retained full report is 160,188 bytes with SHA-256 `218f82a06009f94612540da26eaf0eba72e01916e595917fd0c5bb487a8d5812`.

An earlier carrier attempt exceeded its 120-second forward budget because aggregate validation reparsed the complete runtime for every function. This revision parses it once and performs the same complete byte comparison. The revised forward and inverse phases completed in about 1.29 and 1.31 seconds under the original budgets. The failed attempt remains recorded separately.

`cold-products.json` binds two independent cold builds of the original merged source. Their 39 complete products were identical, including the 14,630,912-byte native executable with SHA-256 `35d6005cf0163347e53801c0dbc48d45385846707aaae297c79f50c3c3ed558e`. Both runs used the pinned native compiler and linker, 35 modules per build, complete supervised process receipts and actual ELF inspection. The recorded build qualification concerns those exact original source trees; the source roundtrip has its own qualification fields.

## Linker limit closure

The first combined candidate contained 32,790 external-call relocations, exceeding the unchanged limit of 32,768. Complete-body placement moved 36 functions between modules without changing their bodies or the support units. Actual ELF inspection of both cold builds measured 32,688 external calls, leaving 80 entries of headroom. `placement.json` retains the exact moves and the source count, including support-unit calls.

The compiler, linker, stack budgets, 14 source/build limits and global completion gates remain at their established values. This package provides reproducible merged source and scoped qualification; the full PyTorch rewrite remains an ongoing project.
