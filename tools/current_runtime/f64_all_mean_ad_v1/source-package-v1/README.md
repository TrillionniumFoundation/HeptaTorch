# Bounded F64 all-elements mean and held-view lifetime

This source increment implements native F64 `Tensor.mean()` with rank 0–4 and
logical count 0–256. It changes four existing complete HIA functions and adds no
function. The final source is `6c5e734a3821ffae4b55b0b5e94e83e355785accb488b55415232ec007ca1ba1`;
the actual freshly compiled image is
`7cf5f7b088a2a97d7515bbf910b5addaa547e145ded6d74b8c84e6580c887bae`.

## Behavior

`reduce` recognizes F64 action 8, performs logical-order binary64 accumulation,
then divides by the element count with the existing native `half_div_f64`.
Empty input produces NaN. F32 and existing F64 sum branches remain available.
The first-order VJP broadcasts `seed / count` to the input. A retained output
gradient receives the original seed, including repeated backward and prebound
gradients; the caller's explicit seed object is not modified.

The independent lifecycle tests also exposed an inherited F64 sum defect:
releasing a strided or overlapping parent view cleared its live tensor row while
an incoming graph edge still referenced it. The release successor selects only
private, live, tracked F64 kind-44 descriptors with positive incoming references.
It uses the existing complete `f64ad_node_valid`/`f64permview_valid_v1` checks and
the original exact `stridedchain2414_incoming_valid` census. Zero-reference cleanup
and the previous release paths are unchanged.

## Actual finite validation

The original builder completed 31 fresh compiler processes and one linker process
in 63.318 seconds. All 32 exited 0 with complete streams and no stderr. All 57
registered input identities remained unchanged. The original 14 resource limits
remain in force, with 32,452 external calls out of 32,768. All 27 unchanged objects
match their previous exact bytes; stack, all objects and complete link request
were independently checked.

The same physical image passed 41 frozen mean/sum tests, 168 unchanged prior
regressions, 8 independent frozen mean/sum cases, and 2 independent released-parent
sum controls: 219 finite cases. Expectations are analytic binary64 calculations;
this task did not execute PyTorch. Full reports and the independent peer custody
locator are included. No default, source33, original35 or full-rewrite
qualification is transferred from previous images or claimed here.

The preceding cf10 image passed 41 + 168 but failed two independent lifecycle
cases. Those complete failures and the actual owner snapshots remain preserved.
The first held-view draft added a signature beyond unit04's original 256 limit;
the final code reuses its existing complete validator and does not relax that
limit. `checkpoints/held-view-source-v4` in the parent namespace remains the
historical source-only checkpoint and is not rewritten as a native result.

## Reproduction and custody

`source/generate.py --basis BASE/runtime.hepta --output NEW_DELTA` requires exact
baseline source `36e91ef9c68841ced1b990c5408b280c41ecede770f32f0314c5f42daf7081f5`.
`source/materialize.py` accepts `--basis-source`, `--basis-build`, `--builder`,
`--delta`, and a fresh `--output`; add `--memory-only` for source-only checks.
The baseline build receipt is the actual b8c3 strict pair. The unchanged builder
pin is `7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46`.
Complete old/new function files and whole-source/unit inverse evidence accompany
the generator. The two frozen runners expose their normal `--help` interfaces.

The complete own custody container has already been sealed and independently
stream-read: 4,000 originals / 309,033,566 bytes. Its 34,053,708-byte XZ SHA-256 is
`720a4d9e3ba914bbf6575c76a29deda2ecf79364157f4d468511d78b7ce6b8e7`.
Its complete public payload is an additive follow-up publication; this source
packet does not claim to contain those full process streams or native inputs.
The independent peer's complete 442 originals are already in the commit recorded
in `peer-custody.json`.

## Remaining scope

This increment covers the all-elements operation with `keepdim=False`.
Dimension-wise reduction and general dtype/layout coverage remain separate work.
Current tracked F64 scalar sum/mean results cannot yet be parents of unsqueeze or
reshape views; this also blocks tracked F64 `keepdim` wrappers. That successor
gap is explicitly open and is not hidden by the 219-case scope above.
