# Native F32 Tanhshrink from the fixed integrated 1027 source

This independent candidate reserves command 3 / unary selector **65552** and
first-order graph **73**. It does not depend on the Softsign candidate. The
projection admits the exact 1027-function parent, changes six declared routing
and gradient-ownership bodies, and adds nine functions. Both reconstruction and
the full byte inverse to the parent are checked, followed by the parent's
original800 ancestry. The current candidate contains 1036 functions.

The native forward executes `x - tanh(x)`. A separate native temporary holds the
rounded tanh result with its own Storage and Version. The graph saves that
temporary with full ViewInfo. The runtime command finalizer collects the
unpublished temporary node after publishing the actual output. Its
backward computes `dy + ((-dy) * (1 - t*t))` in the original sequence of F32
operations. Two real graph-parent edges retain the direct seed alias and the
owned tanh contribution separately, then use the existing InputBuffer merge and
Version update. The kernel does not assign a synthetic gradient version.
Algebraically replacing this expression by `dy*t*t` changes actual
Torch results: the initial fixed-reference probe found 260 such differences in
525 small cases. No Torch or host arithmetic executes in the native kernel.

The parent tanh implementation is retained for magnitudes above 0.125. Smaller
inputs use the degree-15 tanh series evaluated by existing native F64 primitives
before the F32 rounding. This avoids cancellation from forming expm1 quotients
near zero. Coefficients are the rational Taylor coefficients through x^15;
they are not fitted to qualification results. The original parent function is
unchanged.

The tanh temporary uses the native unary TensorIterator layout. The final
subtraction uses both actual input descriptors through `pointwise_layout`.
For example, the fixed real Torch probe preserves strides (1, 100, 2) for shape
(2, 1, 3), and emits strides (1, 1) for empty shape (2, 0). The numerical gate
checks the complete output and retained-gradient metadata and storage.

The frozen matrix contains 2376 cases: all 720 existing input/seed geometries in
both gradient modes, 928 direct-leaf cases, and eight overlapping-view cases
whose derivative must cancel to zero. It includes signed zeros, subnormals,
infinities, quiet/signaling NaNs, near-zero cancellation boundaries, tanh
saturation, vector-width boundaries and tails. It executes 1192 seeded first
backwards. Direct leaves remain direct leaves in both implementations.

Finite comparison is fixed before native measurement at relative 2e-6 plus
absolute 2e-7. NaN classification, infinity sign, zero classification and zero
sign are exact independent requirements. The original twenty lifecycle/dtype controls
cover repeated backward, root-handle release, input mutation, output mutation,
hidden-tanh mutation and unsupported dtypes. Input and final-output mutation
must remain allowed; hidden-tanh mutation must reject backward. Empty saved
values receive the same version check. Three additional direct-leaf cases retain
the first public gradient through a second backward, checking Version 0 then 1,
stable Storage/Version identity and an unchanged source and seed. A real native address-space allocation
refusal must roll back the complete Owner and recover after limits are restored.

## Executed qualification

The v5 pipeline completed on 2026-12-10 with an authoritative process exit of 0,
complete stdout and stderr, and no stderr output. The source, numerical and
readback outcomes remain separately recorded:

| Gate | Actual result |
| --- | --- |
| Source admission | 32 corrupted candidates rejected by both production readers: 64 refusals; complete inverse to the fixed 1027 parent and original800 ancestry |
| Two cold builds | 1036 functions, 22 units, 46 compiler/linker processes; independent files with identical full ELF and object bytes |
| Fixed-reference producer | All 2376 cases, 1192 seeded first backwards, 928 direct-leaf cases, all 23 lifecycle controls |
| Real allocation refusal | Native status 3 under a 16,363,520-byte address-space limit; complete Owner rollback and successful forward/backward after restoring the limit |
| Separate source-only reader | All 2376 original matrix numerical predicates; 151 native process records, 40,423 frames and 13,968 physical Owner files |

The dense singleton regression now produces retained gradient strides (3, 3, 1)
on the first backward and (3, 6, 1) on the second, both with Version 0, matching
the unchanged real-reference control. All three direct-leaf repeat controls
produce Versions 0 then 1 while retaining the same Storage and Version handles.
The complete original input matrices and comparisons remain unchanged.

Candidate source SHA256 is
`01a33335b9fc72a324cba39b204b79ed4f0d588efde0ec27d1af65292f0db3bf`;
the actual ELF SHA256 is
`107de773266e4442eedfb2e123f71923edefb0763f780040e7fdc2b1d0c9643c`.
The producer report SHA256 is
`dd18f0291b5835aacbd387eb19a34c99d1b2a6339675b6966d215951b3631a86`;
the independent reader report SHA256 is
`af680a3d50592c47e419f71dc964dc31fa334b386257d1511fea92f727e70fff`.
See [qualification-v5.json](evidence/qualification-v5.json) for process identities,
exact commands, all report hashes and the full evidence archive reference.

The reader reuses the frozen producer's main-matrix numerical predicates and
the original physical replay implementation. It consumes every lifecycle and
resource frame and Owner byte; it does not separately re-evaluate those two
families' numerical predicates. It executes neither the native program nor
Torch. The producer and reader do not assert NaN payload identity, higher-order
AD, other dtypes, combined-operator qualification or full PyTorch equivalence.

Primary semantics are pinned to the installed official Torch wheel commit
`d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`:
[functional Tanhshrink](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/torch/nn/functional.py),
[TanhBackward CPU kernel](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/native/cpu/BinaryOpsKernel.cpp),
[saved-result autograd declaration](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/tools/autograd/derivatives.yaml).

The graph73 second parent edge has a private incoming-merge path. If the first
seed alias cannot be accumulated in place, the two actual incoming stride arrays
select the same contiguous, channels-last, equal-dense or general TensorIterator
layout as the sum. The original incoming constructor binds independent Storage
and Version and physically writes the logical sum through that layout. Other
graphs and graph73's first edge call the complete unchanged previous merge body.
The observed v3 failure (second retained gradient singleton stride 3 instead of
6) and its complete original source remain under evidence; no public metadata
or comparison assertion is changed to hide that failure.
