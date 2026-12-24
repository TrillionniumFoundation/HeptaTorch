# Ordinary F32 cumulative Conv2d, Frac, and Adam snapshot

This is a self-contained, cold-buildable HIA source snapshot. Its native image passed **3,918 fixed observations on the same image**: the previously frozen 3,822 observations plus 96 Adam observations. This package does not claim a complete PyTorch implementation.

## Reproduce the source and stored qualifications

Use Python 3 on Linux x86-64 with assertions enabled:

```sh
python3 -I -B -S restore_source.py --output restored
python3 -I -B -S verify_source.py --package restored --inverse-output inverse-restored
python3 -I -B -S verify_qualifications.py --package restored --output comparisons
python3 -I -B -S REBUILD_SOURCE.py --package restored --output cold-rebuilt
```

The first command verifies exact namespace membership, all shard hashes, the decoded content-addressed member set, file bytes, and modes. The source verifier checks the complete current 82-file source tree, 14 client files, and nine complete reference trees: the five original source components, the two immediately preceding cumulative source snapshots, and the two shared-forward/clone donors. It reconstructs every parent file in both directions and checks complete function bodies, all old typed ABIs and owners, the module graph, and the unchanged 14 build limits.

The cold builder uses the bundled fixed compiler and linker with the unchanged original build script. It builds 64 objects, links once, and checks every one of the 65 ELF products, all 24,053 relocations, and the complete link request against the frozen original products. It never executes the resulting native runtime. The image is 16,777,216 bytes, SHA-256 `3e37724f2177ac83ffc66906804d98a7b6471cab836352fd853ac98eab404753`, with zero space remaining under the original image limit.

## Qualification boundary

There are 19 separately frozen groups:

| Group | Observations |
| --- | ---: |
| Mish | 152 |
| Original bounded Saved messages | 42 |
| Hardtanh and ReLU6 | 252 |
| LeakyReLU and Threshold | 324 |
| Hardsigmoid and Hardswish normalization composition | 384 |
| F32 normalization | 494 |
| PReLU | 272 |
| PReLU supplemental Saved diagnostics | 32 |
| Softplus and Softsign | 400 |
| Frac | 168 |
| ELU, CELU, and SELU | 410 |
| Hardshrink and Softshrink | 392 |
| Tanhshrink | 200 |
| Conv2d | 300 |
| Adam | 96 |
| **Total** | **3,918** |

The complete groups retain their original cases, references, comparison programs, tolerance and CPU policies, lifetime and Owner checks, and fresh wire replay. The bounded Saved-message group includes its original scalar and low-rank F64 controls; the package therefore does not label every input as F32. The stopped F64 geometry/high-rank investigation remains stopped.

The stored-qualification verifier reruns only the original comparison programs over the recorded data. It does not rerun native workers or Torch and does not transfer results from parent images. The records contain 3,890 fresh wire replays, 3,848 ordinary Owner sessions, 168 bounded-message Owner audits, and 28 configuration observations.

The original 79 failing Frac gradient-version observations are retained with their complete baseline comparison. The new observations close them through the actual incoming-alias/copy/accumulation mechanism; the other 89 Frac observations remain passing. Earlier cumulative candidates whose original linker refused the image remain recorded as failures. Independent NLL, cross entropy, pooling, and Dropout branches are not counted in this snapshot.

## Source and evidence layout

`changes/` exposes full modified/new HIA functions and the explicit `optim.py` delta relative to the previously qualified Conv2d/Frac image. The decoded package contains all current and reference sources and clients, complete file and function inverse data, the fixed toolchain, original control programs, stored references and observations, comparison results, and durable process authority.

All source and client bytes are preserved. Public evidence projects private filesystem identities and network strings, including encoded logs and JSON strings containing nested JSON. Each affected public plan has an explicit top-level observation identity rebinding; case semantics, Owner/replay values, and original comparer bytes remain unchanged. Full original/private projection records stay in the internal handoff. Larger historical evidence belongs to the separate evidence namespace so the exact-membership source namespace remains immutable.
