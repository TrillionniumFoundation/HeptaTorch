# Native F16 and BF16 square root

The HIA runtime now implements forward `sqrt` for F16 and BF16 on command
`3/11`. It uses the existing integer square-root and correctly rounded F32
arithmetic, followed by native reduced-precision conversion. Tensor reads,
result allocation, layout selection, numerical execution and ownership all
run in the HIA executable.

The kernel preserves signed zero and positive infinity. Negative nonzero
F16 inputs produce `0xfe00`; F16 NaNs retain their sign and payload with the
quiet bit set. The locked AVX2 Torch BF16 reference produces `0xffff` for
both domain errors and input NaNs, including scalar tails. These rules are
tested directly across every input encoding.

## Executed qualification

The complete standalone invocation passed 4,604 cases and 806,422 elements
against the fixed official PyTorch 2.15.0 CPU wheel. Each of F16 and BF16
executes all 65,536 encodings in full vector blocks and again in scalar-tail
batches. A separate reference uses integer comparisons against the square of
each rounding midpoint and independently checks 352,924 non-NaN results.

The 374 ownership cases check exact logical and physical bytes, shape,
strides, independent Storage and Version objects, unchanged inputs, output
survival after input release, and successful-prefix transaction rollback.
The other 4,230 cases cover every encoding in scalar-tail batches. Coverage
also includes rank 0–4, empty tensors, dense axis permutations, layouts
materialized by preserve-format casts, and the existing 262,144-element
constructor limit.

Both dtypes encounter an actual allocation refusal under `RLIMIT_AS`; the
owner remains unchanged and the identical request succeeds after restoring
the limit. Same-frame sqrt chains and stale handles are checked. Eight
retained routes verify Half ReLU, negation and round, plus F32/F64 square.
All eleven locked-reference provenance checks pass.

Two cold builds regenerate all 16 objects and the complete 861-function
image with identical bytes:

| Item | SHA-256 |
| --- | --- |
| Source | `39cb022a076e92d845899d3ff4f33a99f5e5d9824080d6f2b0a0957d1623edfa` |
| ELF | `3c9c04c60ffbaff1bc685069caed048f252b58e0831d25a7f6f62f69ede9ad17` |

`execution.json` records the actual run, build and independent reference
identities. `source-controls.json` retains 61 rejected source mutations and
20 independent numerical boundary checks. The source controls are separate
from native numerical execution.

## Reproduction and composition

```sh
python3 -I -S -B tools/current_runtime/half_sqrt/ci.py \
  --prepared-runtime /absolute/path/to/fixed858 \
  --oracle-python /absolute/path/to/pinned-oracle/bin/python \
  --install-report /absolute/path/to/pytorch-install.json \
  --output /new/absolute/half-sqrt-run
```

The standalone projector binds the fixed858 source. Its
`apply_extension(parent)` entry also composes with other native operators
when the 29 recorded dependencies remain byte-identical. Only Half sqrt
selects the new route; all other requests call the complete preserved unary
dispatcher. The projector rejects duplicate definitions, altered kernels
and dependencies, and verifies the complete source inverse.

The native recovery workflow runs the source controls and this full matrix.
This is bounded CPU forward support. The existing no-gradient constraint,
full dtype/backend contract requirements and canonical runtime qualification
remain explicit; this standalone result does not change full-rewrite
closure counts.
