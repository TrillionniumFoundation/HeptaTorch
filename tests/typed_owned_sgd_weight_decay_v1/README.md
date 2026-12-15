# Typed owned SGD weight decay: independent actual Torch evidence

This package freezes a new 216-case numerical and lifetime population plus a
separate 24-case coefficient-overflow population. It does not edit or reuse the
observations of the earlier momentum168, maximize96, or functionalSGD120
populations as new results.

## Observed result on 2275

The fresh native image SHA256
`6d2960013c37f3e213f0cfa43b3f599b74c3b4fedf2889c9b198e163a9b8ea65`
passed all 216 numerical/lifetime cases against a newly executed official
Torch 2.15.0+cpu reference. The source SHA256 is
`f31230b6b81658a790ec9a23d5edcf7d9794834565eba62ac04abd6766a0bbf0`.

The complete run compared all parameter, gradient, retained gradient, true
parameter view, momentum buffer, and true momentum view images at 19 events
per case. Raw 16-bit payloads, including NaN sign and payload, are compared
without tolerance or NaN-class substitution. Shape, strides, offset, storage
length, Version, requires_grad, leaf/view/base properties, identities, owned
references, public metadata, and all eight native tables are checked.

| Evidence | Actual result |
| --- | ---: |
| Numerical/lifetime cases | 216 |
| Defined-gradient updates | 1,080 |
| None-gradient steps | 648 |
| zero_grad(set_to_none=False) calls | 216 |
| Exact whole-Owner refused frames | 4,968 |
| Native frames | 23,112 |
| Raw16 or image metadata mismatches | 0 |
| Whole Owner snapshots read back | 33,264 |
| Cumulative raw Owner bytes reconstructed | 23,252,334,336 |
| Unique Owner manifests / compressed blocks | 3,340 / 2,674 |

The whole-Owner reader reconstructs every recorded observation and requires an
exact manifest and block census. This is a separate pass over the completed
native evidence.

## Scope and actual intermediate operations

The population covers Half and BFloat16, rank5 and rank64, and counts
0/1/31/32/33/65. It includes 72 finite cases, 72 nonfinite-gradient cases,
24 nonfinite-parameter cases, 24 coefficient-rounding cases, 16 positive
decay coefficients which narrow to typed zero, and 8 signed-zero decay
controls. Momentum is 0, original-F32 0.1, or original-F32 0.9; maximize is
both false and true. Dampening is zero and nesterov is false.

The reference executes real `torch.optim.SGD` with `foreach=False`,
`fused=False`, and `differentiable=False`. Gradients are installed using
real identity-as_strided backward with offset, stride2 seeds. It separately
executes actual negation, out-of-place weight decay, typed momentum multiply,
typed momentum addition, and the parameter update to preserve stage evidence.
These are actual Torch operations, not an analytic arithmetic replacement.

All 1,040 executed out-of-place decay stages agreed bit for bit with separately
executed in-place addition witnesses. Positive coefficients narrowing to typed
zero were still evaluated: 60 of 80 such stages changed the values. The
reference also captured 286 stages distinguishing original-F32 momentum
multiplication from prematurely rounding that coefficient to the parameter
dtype.

First momentum clone Version0, later multiply/add Version+2, parameter
Version+1, true view sharing, retained state after optimizer drop, genuine
defined empty gradients, None skips, gradient clearing, late-frame rollback,
and full reclamation retain their independent assertions.

## Overflow domain remains explicitly open

The separate 24-case runner observed 8 successful steps and 16 typed-alpha
overflow refusals, including zero-element tensors. It compared the original
actual tensor images without modification and reconstructed all 1,352 Owner
snapshots. Its report is deliberately
`OPEN_TORCH_ERROR_STATE_NAMESPACE_DIFFERENCE`, and the process exits **2**.

For the 16 exceptional steps, actual Torch retains an empty
`optimizer.state[parameter]` dictionary created before the conversion error.
The native protocol atomically rolls the entire refused frame back and has no
state entry. Parameter and gradient images, step admission, and the native
rollback contract were verified, but this exception-side state namespace
difference is not called full Torch equivalence. Original actual observations
and all 16 discrepancies are retained in the report. The 24 probes do not
claim to cover every F32 value between a dtype maximum and its rounding
overflow midpoint.

## Reproduce

Use new output directories and a freshly built image. Do not resolve the venv
Python symlink; invoke the venv path itself.

```sh
"$TORCH_PY" -I -B tests/typed_owned_sgd_weight_decay_v1/reference.py \
  --wheel "$OFFICIAL_WHEEL" --output "$REFERENCE"

python3 -I -S -B tests/typed_owned_sgd_weight_decay_v1/run.py \
  --binary "$ELF" --reference "$REFERENCE" --output "$NATIVE"

python3 -I -S -B tests/typed_owned_sgd_weight_decay_v1/owner_replay.py \
  --records "$NATIVE" --output "$OWNER_REPLAY"

python3 -I -S -B tests/typed_owned_sgd_weight_decay_v1/domain_run.py \
  --binary "$ELF" --reference "$REFERENCE" --output "$DOMAIN"
```

The last command returns 2 for the documented open state difference; do not
turn that into a PASS. All other mismatches or transport failures also remain
failures. `run.py --case <literal-id>` selects a diagnostic subset;
`complete216` is true only after the whole unchanged numerical population.

## Inputs and persistence

The 216-case population digest is
`ad259f72bfa4659c932a2dbc3b1061da70bd25d430b39c3e75b4594ccf23203a`.
The separate 24-case domain digest is
`d70ec5953faa80a7ddc7b299b487290745f10eab8382893309cff07e8307d789`.

Official Torch is fixed to git
`d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`, CPU AVX2, one thread, and
wheel SHA256
`0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3`.
All 12,567 installed official members are verified before and after collection.

The exact reused transport/physical readers are the hash-checked
`typed_sgd_v1/run.py`, `typed_backward_branching_v1/run.py` and its declared
dependencies, and `rankn_views/owner_cas.py`. Official-wheel custody comes
from the hash-checked `unified_owned_sgd_v1/gate_support.py` and its frozen
member reader. Native invocation binds all producer, dependency, and ELF
bytes before and after execution.

The records directory contains exact original reports and the three Library
receipts for actual reference, complete native216, and domain24/Owner replay.
Every archive member was compared byte for byte with the original local
artifact before persistent storage. This scoped result does not qualify a
complete PyTorch rewrite.

## Independent strict-range discovery and preserved failures

A separate 16-case actual population probes the first F32 above each dtype's
maximum and the last F32 below its rounding-overflow midpoint. Counts are
0/1/32/33. All 16 actual steps raise, including defined empty gradients.
The original2275 image instead succeeds on the first Half case
`wd=0x477fe001`; its error record is preserved.

A further independent LR16 population covers exact maxima and the next F32,
with momentum0/0.1 and counts0/1. The fresh actual run completed with eight
successes and eight RuntimeErrors. Exact-max empty updates increment the
parameter Version. None gradients skip both coefficients. Nonzero momentum
failures retain empty state dictionaries, while momentum0 failures do not
create state. Both original2275 entrypoints, owned opcode72 and functional
opcode229, incorrectly accept the first next-F32 coefficient.

The LR collector's original source and mathematical traversal remain unchanged.
Three original attempts were killed and are retained without qualification.
The independent `lr_range_streamed.py` wrapper then completed with 335,080KiB
maximum RSS. It reuses the pinned streaming hash loop, rechecks all 209,530,490
wheel bytes, all seven metadata fields and all 12,567 official installed
members, and records the exact one-expression wheel-read adapter separately.

```sh
"$TORCH_PY" -I -B tests/typed_owned_sgd_weight_decay_v1/alpha_range_reference.py \
  --wheel "$OFFICIAL_WHEEL" --output "$WD_RANGE_REFERENCE16"
python3 -I -S -B tests/typed_owned_sgd_weight_decay_v1/alpha_range_run.py \
  --binary "$ELF" --reference "$WD_RANGE_REFERENCE16" --output "$WD_RANGE_NATIVE"

"$TORCH_PY" -I -B tests/typed_owned_sgd_weight_decay_v1/lr_range_streamed.py \
  --wheel "$OFFICIAL_WHEEL" --output "$LR_REFERENCE16"
python3 -I -S -B tests/typed_owned_sgd_weight_decay_v1/lr_range_run.py \
  --binary "$ELF" --reference "$LR_REFERENCE16" --output "$LR_NATIVE16"
python3 -I -S -B tests/typed_owned_sgd_weight_decay_v1/lr_range_run.py --functional \
  --binary "$ELF" --reference "$LR_REFERENCE16" --output "$LR_FUNCTIONAL8"
```

The owned runners retain exception-state namespace differences as OPEN,
with exit2, when all tensor and native rollback predicates pass. A numerical,
status, custody or structural mismatch remains a failure. The functional
option selects the eight original momentum0 observations without changing
them.

The strict-alpha successor has not been qualified by these tests: the executor
disconnected before its cold-build completion could be read. Complete actual
references, the three interrupted LR attempts, and the original2275 native red
records are retained in the two additional Library archives identified by
`records/range-library-receipts.json`. The original 216/24 inputs, observations
and their prior result records are unchanged.
