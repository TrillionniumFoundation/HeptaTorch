# Public native binary64 square root

The native command `3/11` now accepts no-gradient F64 tensors. Descriptor
validation, rank-zero through rank-four traversal, output layout, allocation,
square-root arithmetic and ownership execute inside the HIA application.
The kernel supports actual offset, gapped, overlapping, zero-stride and empty
F64 aliases through the existing tensor accessors. Results own independent
Storage and Version objects.

## Exact native arithmetic and the reference backend

The finite arithmetic is the existing integer `sqrt64` primitive from
`tools/dtype-f64/f64.hepta`, whose complete body is pinned by SHA-256. The
projector admits exactly its symbol rename and a replacement of the input-NaN
branch. Every finite-arithmetic instruction remains unchanged. Input NaNs
retain sign and payload with their quiet bit set; signed zeros and positive
infinity are preserved. Negative nonzero inputs produce positive quiet NaN.

The primitive forms an exact two-word integer radicand, computes its square
root with a restoring recurrence, and uses the exact remainder as the sticky
bit for binary64 round-to-nearest-even. The existing mathematical review and
independent integer reference are described in
[`SQRT_REVIEW.md`](../../dtype-f64/SQRT_REVIEW.md).

The locked PyTorch CPU wheel uses MKL for relevant square-root routes. Its
finite output can differ from correctly rounded binary64. This is observable
with the current AVX2 reference as well as the earlier retained review. For
`0x3fefffffffffffff`, MKL returns `0x3ff0000000000000`, while exact rounding
returns `0x3fefffffffffffff`. The public kernel retains its exact RNE result.

The observer runs **both** comparisons. Every native output must pass the
independent integer-isqrt reference and the separate squared-midpoint check.
Every Torch mismatch is written to `strict-torch-mismatches.jsonl`, including
the original input and both output words. Positive finite mismatches also
record the independent rounding and strict one-ULP results. No tolerance
replaces exact equality, no original failed report is modified, and the strict
comparison remains `FAIL` whenever any word differs. The complete driver's
aggregate status is then `PARTIAL`, and it exits with code 2. Native RNE
qualification is reported separately as `PASS` when its complete gate passes.

## Qualification

The numerical matrix contains 271 cases and 570,348 elements. It exercises
every binary64 exponent class with seven mantissa boundaries and both signs,
65,536 seeded arbitrary encodings, another 65,536 positive finite encodings,
all subnormal bit positions and their neighbors, special scalar values,
actual alias geometries, vector/tail lengths, the largest F64 constructor
frame and a 262,144-element broadcast alias/output. Every positive finite native result must reject both
adjacent representable outputs under the independent RNE-cell checker.

Each case checks exact RNE logical and physical bytes, Torch output geometry,
dtype, input immutability, shared alias ownership, fresh result ownership,
backing/input/result lifetimes, stale handles and successful-prefix rollback.
A same-frame two-sqrt chain and four unchanged F32/F64 routes exercise the
dispatcher composition. A mutation control checks shared version increments, new reads and old-output
independence. A real allocation-failure/recovery control preserves the whole
owner and retries the identical packet after restoring `RLIMIT_AS`.
The complete original-parent request is retained and must return its previous
unsupported error without changing ownership.

```sh
python3 -I -S -B tools/current_runtime/f64_sqrt/ci.py \
  --prepared-runtime /absolute/path/to/fixed858 \
  --oracle-python /absolute/path/to/pinned-torch/bin/python \
  --install-report /absolute/path/to/pytorch-install.json \
  --output /new/absolute/f64-sqrt-run
```

The driver checks the fixed compiler and linker, rebuilds all 16 objects
twice, requires identical objects and ELF, and runs all eleven original
oracle-provenance checks. It retains the actual backend configuration,
separate oracle/native byte streams, complete mismatch records, build receipts
and process exits. `apply_extension(parent)` and the observer's
`source_admission` callback support a separately verified common image without
changing the complete matrix.

This is a public native CPU forward implementation with exact RNE arithmetic.
The stricter fixed-MKL bitwise requirement remains open. F64 differentiation,
other backends and the complete declaration/system contracts retain their
existing acceptance requirements and counts.
