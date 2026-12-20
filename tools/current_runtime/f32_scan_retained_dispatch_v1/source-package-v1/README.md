# F32 scan retained-gradient representation successor

This source candidate follows the generic scan VJP delta. It has not yet been compiled or run as a native image. The frozen original 22 lifecycle cases remain unchanged and must all run on a newly built image.

## Observed failure

The first actual 22-case lifecycle run on native image `ef5aa2d7a4f66e3b43148abed8f5d870d79185491109af5a9fea87536611c910` passed 6 cases and failed 16. Every failure occurred when reading a retained nonleaf scan gradient through opcode 91, after its first leaf derivative had already passed. The complete report is 40,233 bytes with SHA-256 `98de60bf110990eaf5cadd0217b9005710ad088c5f0db93b902b6db9588ce424`.

An additional six-case representation observation kept the native image fixed. Retained multiplication gradients passed both directly and through a view. Direct cumsum and cumprod retained gradients passed. For scan through a view, reading the retained gradient and the scan metadata both returned status 9; the leaf derivative and public audit passed. This observation is recorded separately from the original matrix.

## Representation boundary

The existing standalone scan path requires its bound gradient to satisfy `scanad3845_gradient`. The generic F32 scheduler reserves an ordinary descriptor and binds it using the existing generic ownership path. A valid generic descriptor can therefore fail the standalone typed-gradient predicate, making the scan chain fail validation even though the generic gradient remains valid.

`scangrad_v1_generic_bound` admits only an existing F32 scan node of rank 0 through 4 with a nonzero, distinct bound F32 ordinary gradient. It checks the original node/generation private identity, the binding-present flag, ordinary nontracking gradient state, a positive gradient reference count, complete prior descriptor validity, and exact original shape/dtype/count equality. It specifically requires the standalone typed-gradient predicate to return zero. Typed gradients therefore keep their original representation path.

The private identity and full prior descriptor validator are reused whole. The prior validator's complete static call closure has 181 functions and does not call the scan binding, scan chain, gradient binding, or current descriptor validator; this adapter adds no such recursion.

## Exact changes

1. `scanad3845_binding` replaces one gradient predicate call with `scangrad_v1_gradient`. This helper first executes the original typed predicate unchanged. Only a failed typed classification may enter the narrowly selected generic binding predicate. All following original generation, reference-count and shape checks remain unchanged.
2. `gradient_get_public` keeps the original full scan-chain admission. An admitted generic binding then uses the complete existing previous getter and generic publication path. All typed bindings use the unchanged standalone getter, including its existing public-reference handling.

Exactly two helpers are added, and exactly two existing bodies change. The reviewed projection grows from 3,736 to 3,738 functions; a matching full 3,940-function integration grows to 3,942. The applier records actual whole source identities and counts. It pins nine complete original bodies and retains exact full-body and whole-source inverse reconstruction.

No classifier allocates, changes a generation, publishes a handle, changes reference counts, releases Saved objects, or clears an error. Existing publishers, reference ownership and release paths remain responsible for their original obligations. No resource limit changes.

## Apply

Run `apply_delta.py --source /absolute/input.hepta --source-sha256 FULL_SHA --output /fresh/output`. The output contains both complete old/new bodies, both complete new helpers, explicit inverse edits, the generated full source, static control-flow/type/call checks, and a source report. Applying the delta does not transfer any native qualification.

Required next validation: a new native cold build, the original unchanged 22 lifecycle cases, original 68 shape cases and standalone scan regressions. Finite classifier models will be reported separately with their declared predicate/ownership boundaries.
