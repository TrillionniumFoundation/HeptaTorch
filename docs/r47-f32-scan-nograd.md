# F32 cumulative scan no_grad source increment

The HIA function `scanad3845_make` now returns its already validated detached forward result when gradient recording is disabled. This fixes the four observed scalar and vector `cumsum` / `cumprod` failures without changing the enabled-gradient path or either Python transport client.

The source increment is available in [ordinary_f32_scan_nograd_lean_r47_v1](../tools/current_runtime/ordinary_f32_scan_nograd_lean_r47_v1/README.md). It is pinned to the complete 2604 source assembly. The current cast/int64 development profile is preserved; applying this increment to a different assembly requires an explicit composition and a new cold build.

## Actual verification

The fixed PyTorch reference contains 32 F32 observations: ranks up to three, scalar and empty inputs, unit-gradient backward boundaries, explicit no_grad, and zero-product cases.

| Executed image and client | Matching observations | Differences | Complete Owner snapshots |
| --- | ---: | --- | ---: |
| 2604 baseline, canonical | 28 / 32 | Four no_grad scalar/vector scans | 98 |
| 2604 baseline, matching | 28 / 32 | The same four cases | 98 |
| af97 candidate, canonical | 32 / 32 | None | 98 |
| af97 candidate, matching | 32 / 32 | None | 98 |

Both candidate jobs exited with code zero. Their full request/response streams replay byte-for-byte, all eight Owner tables and 84 descriptor fields are checked, and both native children in each comparison exit cleanly. The original baseline failures remain in the evidence.

The original cold build executed all 64 compiler processes and one linker process successfully. Only `scan3920v1_12` changed; the other 63 ELF objects remain byte-identical. The executable is 16,601,088 bytes with SHA256 `af97b8761f833663feaa6604e8788dc8e4e010cf9937b3713f1bbec728f5bf87`.

The resulting source has 4,431 functions, 45,180 blocks, 212,204 instructions and 24,497 external calls in 64 units. All 14 original limits, complete unit ABI and dependency checks, and full source/client identities are retained. All 28 client files are unchanged.

## Portable source replay

Use Python 3.12 or later with an exact base containing `source82`, `client14`, and `canonical-client14`:

```sh
python3 -I -S -B tools/current_runtime/ordinary_f32_scan_nograd_lean_r47_v1/apply.py \
  --base-assembly /absolute/exact2604/assembly \
  --output /absolute/new/scan-assembly
```

This command reconstructs source, checks the complete function and manifest inverse, and verifies recorded evidence. It does not invoke a compiler, native executable, or PyTorch. Its recorded execution used the declared 300-second / 2-GiB budget, exited with code zero, and reproduced all 82 source files and 28 clients exactly.

The package contains 141 files totaling 7,196,036 bytes. A lossless, checked XZ stream retains all 1,169 original logical records, including unsuccessful runs, process records, full ELF objects, Owner data, wire data, and the original package manifests. The original transformation and verification predicates are retained; the two reader changes have complete forward and inverse records.

## Remaining qualification

These 32 observations cover the stated finite boundary. They do not execute the complete upstream test methods or establish full PyTorch compatibility. The af97 image requires its own original 3,918-case and 5,176-case qualification; results from the 2604 image are not inherited. Full SOURCE qualification remains open.

[Machine-readable evidence and actual publication CLI records](r47-f32-scan-nograd.json) bind this document to the source increment, original process records, declared CLI, and individual Git blob identities.
