# Executed Softsign F32 qualification

## Outcome

The sealed 1034-function candidate passed its complete declared Softsign
producer and a separate pure readback:

| Gate | Executed result |
| --- | --- |
| Full source inverse through the fixed 1027 parent to original800 | PASS |
| Corrupted-source controls | 24 candidates, 48 production-reader refusals |
| Two actual cold builds | 22 units per build; all complete sources, objects and ELF bytes equal |
| Actual strict Torch matrix | 2,376 cases, including 1,192 first backwards |
| Lifecycle and dtype controls | 17 cases |
| Actual allocation refusal and recovery | status 3, complete Owner rollback, same forward request and backward succeed after restoring the limit |
| Pure main-matrix numerical replay | All 2,376 original comparisons pass |
| Pure complete physical readback | 40,210 frames, 151 native processes, 13,878 Owner snapshots, 30 refusal frames |

The producer status is `PASS_STRICT_MATRIX_AND_LIFECYCLE_RESOURCE`.
The independent process returns
`PASS_NUMERICAL_AND_COMPLETE_PHYSICAL_REPLAY`. It reuses the frozen numerical
predicates and reads their original inputs, responses and physical Owner
snapshots. It does not independently reimplement all predicates, launch the
tensor runtime or import Torch. Lifecycle and resource numerical checks ran in
the producer; readback verifies all of their physical state transitions and
refusal rollbacks, without claiming to rerun their numerical predicates.

This closes the declared bounded CPU F32 Softsign candidate. It does not
qualify a later combined activation source or establish full PyTorch
equivalence. In particular, the 1027 parent does not contain LogSigmoid.
No numerical credit is transferred to any future merged source.

## Exact identities

| Entity | SHA256 |
| --- | --- |
| Fixed integrated 1027 parent | `43ac7a862950364431fa48dac5147676fdb6288b46a213d805499672dc45b5e4` |
| Final native HIA source | `d0ed4f25f5ad81f92d6547c53693b2ee44a749fc2e032bf694030cc470ec6793` |
| Both native ELF images | `ebf2d7a82e07d0c0ee8a80c7db9041f80c0155026c242338d1117c19142f6c5d` |
| Final v4 source contract | `663b1efd4b58ff575f040f3bcb6436f22f2772933feb7e8679a6d61c9be10dc9` |
| Projection implementation | `49e31c2cf6890058f7e2f3173441467dd95e0768d43394bb584c72eb054d67f2` |
| Numerical producer | `0fa0a0eff8d5416c248ecceef100f54e17ec12c252cc086300058ebf556972f4` |
| Final lifecycle controls | `55a36cd872861c719e3697470ec32fc4d67dc94d3aff1b6047a096e2347d8644` |
| Pure reader | `f4b7263ddf9ebd8c2bfb87d503db9b4d73792eab9edd8437fc66f6855455d9a2` |
| Frozen original replay library | `fc6aee39bbeefcfb0ae427f6b49b28bfa3e7ebdd68c62acb2dfb2732fb664dea` |
| First cold build receipt | `22cdc1d90311c6e8fd3c4f335ea06f04bed389009c51fd20b2c118da3a1eb9a8` |
| Second cold build receipt | `3f40b8db6e14a7a60c805f57bae7eae120c49d8b82c6f2eaacefca52e920a986` |
| Complete producer report | `0dccc6888633b043b6bf0f3aecb54ec7224768889d908e46f85732678ed23e91` |
| Complete readback report | `99ee8b1f723b44272900fc060c8da58164d0c4f55b60d86e7bd1e8709ed6de64` |
| Complete producer file census | `75213b7f132b8c0d12e201872d059e72db68e704fbc1d5d4b254e3b7d5548783` |
| Complete read-input census | `574e2d6a181c4d0900855ead17d44f5c5184e68a158f68118e2c415001909653` |

The final v4 lifecycle fix changed only the test driver's publication/release
handling. The v3 cold source and ELF bytes remained exactly unchanged. The v4
producer admitted both complete existing cold builds again, including the full
source inverse and independently reconstructed partition, before starting
a fresh strict reference process and rerunning every case.

## Actual numerical and ownership observations

The unchanged input contract contains the original 720 input/seed geometries
under both gradient modes, 928 direct-leaf special/finite rows and eight
explicit overlapping cancellation rows. It exercises singleton, empty,
noncontiguous, permuted, broadcast and overlapping descriptors through rank
four. Forward and gradient values, complete physical storage, logical values,
shape, strides, offset, Version, storage extent, source immutability and cleanup
all pass the frozen comparisons.

The producer performed 270,110 word comparisons: 138,450 finite comparisons,
107,017 NaN-class comparisons and 24,643 exact signed-zero comparisons. The
maximum measured finite absolute and relative errors were both zero. This is
an observation about these concrete rows; the frozen finite contract remains
relative tolerance 2e-6 plus absolute tolerance 2e-7. NaN payload equality is
not claimed. Infinity sign is checked when an infinity occurs; these particular
Softsign outputs and gradients produced no infinity comparison.

The pure reader reproduced 252,952 main-matrix comparisons, including 121,292
finite, 107,017 NaN-class and 24,643 signed-zero comparisons, again with maximum
measured finite errors zero. The remaining producer comparisons belong to
the lifecycle and resource tests.

The implementation records two actual edges from Softsign to its input. It
sends `dy / d` and `(-dy) * ((x / d) / d) * sgn(x)` to separate edge
workspaces, where `d = abs(x) + 1`. The existing native accumulator merges
the two contributions into owned gradient storage and mutates the real
Version object. Direct scalar, 17-element and empty leaves therefore match
the observed first/repeated backward Versions 1 then 2. The first public
gradient remains readable across the second backward, observes the updated
values and keeps the same Storage and Version identities. Input and incoming
seed bytes and metadata remain unchanged.

Repeated opcode 91 lookup returns the same already-public gradient handle.
The driver verifies this identity, explicitly rejects two releases of that
one handle in a single transaction with complete Owner rollback, proves the
gradient remains readable, and then releases the live publication once.
Subsequent stale-handle access is rejected. Other lifecycle cases cover
overlapping, singleton and empty views, repeated backward, source-root release
before backward and saved-source Version rejection. Bool, I64, F64, F16 and
BF16 requests are refused with status 7 and exact rollback.

The allocation test restricts the actual native process's address space to
16,355,328 bytes. Its first attempted Softsign allocation fails with status 3,
before any successful held pressure allocation. The reader verifies the
complete unchanged physical Owner for the rejected request. The producer
restores the exact original limit, executes the same request successfully,
performs backward, checks the full root cotangent and releases all objects.

## Strict reference custody

The actual reference was the pinned CPU wheel build commit
`d0f2af8b66b20da4baa50644c0cd3f887a2eae2e` under isolated Python 3.12,
with `ATEN_CPU_CAPABILITY=avx2` and one thread for OMP, MKL and OpenBLAS.
All eleven original provenance predicates passed before execution and were
recomputed by the pure reader from the raw inputs.

Both installed snapshots cover 12,567 members and 751,277,549 bytes. Readback
verified the complete official wheel, the independent official member anchor,
all installed raw snapshots and twelve Torch shared libraries, including the
actual mapped CPU implementation. The shared official wheel hash is
`0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3`.
The official member anchor is
`0e5377c5bd2767e35bfbcb81346dbc522ad9864e0d2d68b6a3705e0befd042f0`.

All executed repository inputs and source/build snapshots survived producer
finalization and readback unchanged. Both processes used absent bytecode-cache
prefixes. Readback consumed 9,701,404,624 uncompressed Owner bytes across the
13,878 unique captured snapshots, and checked the complete 17,642-file,
173,912,120-byte execution evidence directory.

## Preserved failures and repairs

| Attempt | Observed failure | Actual repair |
| --- | --- | --- |
| 1033 v1 | Case 1152 expected output strides `(1,6,2)`; native returned `(1,100,2)` for shape `(2,1,3)` | Infer abs, scalar-add and binary-division layout in their actual order |
| 1034 v2 | Case 1441 direct-leaf gradient Version was 0 instead of 1; values matched | Record both parent edges and merge two actual owned gradient contributions |
| 1034 v3 | All 2,376 matrix cases and scalar repeated-backward comparisons passed, then the driver released the same public handle twice | Correct the driver to release one publication once; retain duplicate release as an explicit rejection/rollback case |
| 1034 v4 | No failure | Complete producer and separate numerical/physical readback PASS |

The earlier partial runs remain FAIL. Their original sealed source files,
failure reports, terminal records and original-response diagnostics are under
the three named failure directories in `evidence/`. No failure is relabelled
as qualification and no matrix row or comparison tolerance was removed.

## Published records and retained physical evidence

`evidence/verified-v4/cold-records.tar.xz` contains the actual reports,
compiler/linker process logs and both complete sets of native source,
22 unit sources, 22 object files and ELF bytes. The archive contains 110
original files, totalling 39,954,468 uncompressed bytes. Its SHA256 is
`45f580251a7a89abf2f17d95d9405ad178df9b4825fe066878562448407cf4f5`.
The import verifier checked every member's complete bytes, SHA256, size and
mode against its archive manifest.

`evidence/verified-v4/verified-records.tar.xz` contains the complete producer
and readback reports, both complete file censuses, all 2,376 actual reference
rows, all actual comparison rows, lifecycle/resource records, process receipts,
and both supplementary cold unit manifests. Its 2,398 original files total
32,550,450 uncompressed bytes; archive SHA256 is
`6db880c41ac491d1fa63bbbf595045a3062773b81b2d43a0080c2dbcfc9fd8f0`.

The records bundle is not a copy of every raw physical payload. Complete
request/response frames, physical Owner archives and source snapshots remain
at the execution path below and are individually covered by the published
complete census. The official wheel bytes are shared custody inputs rather
than redistributed in this bundle. The actual pure reader consumed those
complete physical inputs before emitting its PASS.

A separate complete physical archive was then created and every member was
decoded and checked against its exact size, mode and SHA256. On `ai395`,
`/home/qq/heptatorch-work/20261210-96be4b2d/softsign1034/exports-v4/complete-native-evidence.tar.xz`
contains all 17,642 producer files and all three pure-reader files, including
all 13,878 compressed Owner snapshots and every native request/response and
Owner-event stream. This archive is 25,634,736 bytes and expands to 185,416,345
original file bytes; SHA256 is
`96cd7d4d38b392b412ae1ddd1ca2b7f8ae8f4927c634ad84d368d59959ccd9a9`.
Its complete member manifest has SHA256
`99d0f99c31ac1fa61b5912f8ed857793987a530b4460d0944bdb5d98b039891e`.
The receipt is `evidence/verified-v4/complete-native-evidence-bundle.json`.
The shared official wheel remains an external verified input.

Authoritative successful job IDs are:

- Two cold builds: `1a25ef4c094-10ced-1f89`.
- Final producer: `1a25f01c11e-10ced-2129`.
- Pure readback: `1a25f063b82-10ced-21ba`.

On operator host `ai395`, the retained paths are:

- Final aggregate:
  `/home/qq/heptatorch-work/20261210-96be4b2d/softsign1034/sealed-source-v4.hepta`.
- Actual cold builds:
  `/home/qq/heptatorch-work/20261210-96be4b2d/softsign1034/two-cold-v3`.
- Complete actual execution evidence:
  `/home/qq/heptatorch-work/20261210-96be4b2d/softsign1034/numeric-v4`.
- Complete pure-readback result:
  `/home/qq/heptatorch-work/20261210-96be4b2d/softsign1034/readback-v4`.

See README.md for the exact isolated producer/reader invocation. Future
combined activation candidates must preserve the actual numerical kernels,
merge the declared routing sites and earn their own build, numeric and
lifecycle evidence.
