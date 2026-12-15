# Native typed automatic backward integration

The `autograd_v1` build reconstructs a complete native HIA application from the
repository's source constructors. The 2,071-function image includes the retained
2,019-function VJP runtime, typed leaf backward, multilevel view backward, and
new IEEE Half/BFloat16 gradient support.

The finite backward implementation is imported from commit
`37d1a9b8f3ac38d4bcbe1750f166b31fd2801e02`, including its corrected last-edge
release order and singleton-stride preservation. The new IEEE extension accepts
NaN and infinity seeds and uses the existing native arithmetic for accumulation.
It changes two automatic-backward callers, adds two HIA functions, and preserves
the other 2,067 parent function bodies exactly.

## Executed local checks

The [local receipt](local-validation.json) records actual runs against the same
7,954,432-byte native executable. A complete build starting from repository
sources passed the original 35-stage source DAG, subsequent 2019 reconstruction,
all automatic-backward composers, 38 object compilations and one link. Its
complete source and executable match the independent development build.

The new shared-leaf regression passed all 12 scenarios: Half/BFloat16, ranks
5/17/64, independent sibling branches and shared intermediate parents. It ran
84 actual backward calls, 108 complete Owner rollback checks and 798 native
wire frames. It checks published gradient identity, repeated accumulation,
clear/rebind, private parents, continued use after a sibling is released, and
gradient survival after graph release.

The maintained IEEE regression also passed all 52 scenarios and 208 actual
backward calls over 952 wire frames. Four exhaustive cases each cover all
65,536 Half/BFloat16 bit patterns for opcode 220 or 221. Forty boundary cases
check offset/strided seeds and scalar/vector accumulation boundaries. Eight
additional cases preserve the exact inputs that previously refused NaN/Inf,
and now require successful gradients. A missing-Torch negative control fails
before executing native cases; the actual-reference path has no model fallback.

These local results use independent exact arithmetic and native ownership
observations. The local environment has no fixed Torch installation. The
`hia-autograd.yml` workflow bootstraps the pinned native compiler and linker,
rebuilds the complete application, installs the repository's fixed official
CPU wheel, and runs an actual Torch comparison. Fresh CI results remain separate
from this local receipt.

## Reproduce

Build with [autograd_v1](../../tools/current_runtime/autograd_v1/README.md), then
run the [branching regression](../../tests/typed_backward_branching_v1/README.md).
The [IEEE regression](../../tests/typed_backward_ieee_v1/README.md) supplies the
special-value and explicit migration population.
The [IEEE implementation](../../tools/current_runtime/typed_backward_ieee_v1/README.md)
documents the special-value rules and the explicit successor expectations for
the eight previously refused NaN/infinity cases. The original frozen corpora
remain unchanged.

## Integration work still required

This image keeps the bounded CPU Half/BFloat16 view domain and retained-graph
semantics of the imported 220/221 implementation. General DAG autograd, all
operator gradients, higher-order differentiation and full PyTorch API coverage
remain broader work. Combining this route with the 2077 typed-chain/Add image
and the expand/repeat layout extensions requires one shared native image and
fresh regressions. The default runtime and whole-project acceptance status
are unchanged by this integration.
