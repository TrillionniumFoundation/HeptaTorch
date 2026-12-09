# HIA Softplus F32 successor

This independent candidate extends the exact canonical1009 source with Softplus
forward and first backward (command 3, selector 65549, graph operation 70).
The source has 1017 functions in 21 compilation units.

## Native implementation

The scalar beta and threshold parameters are packet words 3 and 4, encoded as
IEEE754 binary64 and converted to F32 in beta-then-threshold order. The native
forward follows the pinned upstream CPU expression
`x * beta > threshold ? x : log1p(exp(x * beta)) / beta`.
The first backward preserves the upstream multiplication and division order,
including overflow and NaN behavior:
`x * beta > threshold ? incoming : (incoming * exp(x * beta)) / (exp(x * beta) + 1)`.

The new HIA log1p path uses the existing integer F64 arithmetic helpers for
range reduction and an odd atanh polynomial, followed by one F32 narrowing.
Its small-input branch avoids rounding F32 `1 + x` to one before taking the
logarithm. The existing expf and prior native arithmetic bodies are unchanged.
The grad-first incoming-layout and preserve branches are explicit for graph 70.

The complete source projection changes six bodies, adds eight, and verifies
the full inverse through canonical1009 to original800. The frozen upstream
anchors in this directory come from PyTorch commit
d0f2af8b66b20da4baa50644c0cd3f887a2eae2e.

## Completed source and build evidence

Source: `8856e75e25d596e15ff955ebe56de1d9f72bdc91987a6528c8f71076a884a761`.

ELF from both independent cold builds:
`bba401048ec600d887e7562c67d7a08cd18f7988230938c577a7e6311eaa7053`.

The actual source-control process rejected all 19 mutations. Both cold builds
completed all 21 compilation units and the linker, for 44 compiler/linker
processes. The complete source, ordered objects and ELF bytes agree between
distinct physical output files. The copied supervisor receipts record actual
exit zero, both output streams complete and durable, and no truncation.

The evidence files in this checkpoint are the exact source-seal, control-stage
and two-cold supervisor logs and receipts. Full physical build archives and
numerical qualification are separate gates; these logs alone are not an
independent replay of all build artifacts.

## Frozen numerical matrix

`cases.py` produces 2984 rows and 2216 first backwards before measurement:

- All 720 inherited input/seed geometry rows under default parameters, plus
  the same 720 rows under negative beta and a zero threshold.
- 1536 direct cases spanning rank zero through four, empty dimensions, SIMD
  boundaries, positive/negative beta, positive/negative zero, infinities, NaNs,
  subnormal parameters and scalar rounding boundaries.
- Eight overlap and transposed-incoming cancellation controls at x = 0, where
  the local derivative is exactly one half.

`qualify_main.py` admits both complete builds and the entire source inverse,
captures all original eleven oracle provenance checks and all 12567 installed
wheel entities before and after execution, and records complete framed native
transport and Owner snapshots. The input generator, helper sources, source
contract and expected build identities are bound before running Torch.

The premeasurement numerical contract is rtol 2e-6 and atol 2e-7 for nonzero
finite values, exact infinity sign, exact zero classification and sign, and
NaN classification with payload bytes retained. The matrix checks full result
geometry, Storage/Version independence, source immutability, retained and root
gradients, owner cleanup and process EOF.

This checkpoint establishes source and two-cold-build status. Strict numerical
execution, an independent physical reader, lifecycle/error/resource coverage
and full cross-operator integration remain qualification gates. The production
full-PyTorch contract registry is not incremented by this bounded candidate.

## Actual numerical blocker retained

The first execution omitted the fixed backend and thread environment and was
rejected by the unchanged reference-admission gate before any native cases.
Its complete exit-one receipt and streams are in
`evidence/reference-admission-v1/`.

The next execution used the declared AVX2, one-thread environment and completed
1473 input rows before failing at case1473: a contiguous 16-element input,
default beta1 and threshold20, forward physical word11. Native returned
`0x00000001` while the actual pinned reference returned `0x00000000`.
The exact-zero rule is unchanged. The worker preserved its failure, finalized
the original eleven provenance checks and both complete12567-member wheel
captures, and closed the native process normally with both EOF observations.
The actual outer process exited one. This partial run is not qualified.

`evidence/strict-main-v2/` contains the exact failed input, reference snapshots,
failure, complete outer stdout/stderr, exit receipt and launch request. Full
framed/Owner records remain a separate publication item. The vector versus
scalar transcendental behavior is the next native repair; the failing1017
source is retained for reproduction.

## Additional frozen gates

`qualify_lifecycle.py` contains nine lifecycle and five dtype cases plus a
real forward allocation-refusal/recovery gate. `qualify_backward_resource.py`
contains the whole mutation-plus-backward OOM transaction, exact Owner rollback,
prior root and retained-gradient preservation, repeated borrowed-token checks
and recovery of the same transaction. These gates use x=0 and beta2 for an
exact one-half derivative. Their source publication does not assert execution
success or independent physical replay.

`execution-environment.json` records the fixed reference environment. All
future executable gates must also use a fresh output directory, the exact
source/build identities and the declared reference environment.
