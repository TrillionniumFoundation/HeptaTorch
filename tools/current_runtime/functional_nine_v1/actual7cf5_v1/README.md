# Nine top-level tensor functions: finite 7cf5 validation

This package adds thin Python entry points for `neg`, `relu`, `sqrt`, `exp`, `log`, `sigmoid`, `tanh`, `clone`, and `matmul`. Each submits the existing Tensor operation to the native HIA process. Numerical work and differentiation remain native.

## Actual result

The frozen eleven-case matrix passed on the complete 13,819,904-byte native image `7cf5f7b088a2a97d7515bbf910b5addaa547e145ded6d74b8c84e6580c887bae`:

- Seven F32 elementwise cases: negative, ReLU, square root, exponential, logarithm, sigmoid and hyperbolic tangent.
- F32 and F64 dense non-overlapping transposed clones: shape, preserved strides, new storage, values and inverse-permutation gradients.
- F32 and F64 2×3 by 3×2 matrix products: exact finite forward values and both input gradients.
- Original explicit seed bytes/metadata, seed.grad, retained output gradients, input values, native audit and clean process EOF.
- Nine exported signatures and non-Tensor TypeError checks.

All 11 native processes exited zero. The unchanged runner recorded **423 checks and 402 complete frames**. The outer run exited zero in 4.7196923 seconds with empty stderr. Every recorded source and native input retained its complete physical identity during that run.

The independent expectations were frozen before this execution in commit `d5f81669ff1ea6c5d24771dae5c2c2b254852606`. They use 80-digit Decimal differentiation for the finite unary cases and exact rational arithmetic for clones and matrix products. These records contain no Torch execution. A separate, explicitly bound Torch comparison may be published later.

## Supported signatures

Eight functions accept `input`; `matmul` accepts `input, other`. Arguments must be HeptaTorch Tensor objects and follow the domains already implemented by the corresponding Tensor methods. This increment supplies no `out`, `dtype`, `memory_format`, automatic scalar/array conversion, device, or broadcasting overloads.

For integration, add `bindings/heptatorch/_functional_ops.py` and append the exact `exports.fragment.py` to the current package initializer. Preserve its other exports. The initializer in this evidence package is the frozen execution input, not a replacement for later mainline additions.

## Restore and verify every record

Run from this directory, choosing an unused output directory:

```sh
python -I -S -B verify.py --output /tmp/heptatorch-functional-nine-review
```

The verifier restores all **90 original files / 549,823 logical bytes**, checks complete content and modes, regenerates the mathematical matrix byte for byte, and verifies every original process terminal and transport frame. It then executes the original eleven-case Python assertions against a read-only transport replay. Every newly encoded request must equal its complete recorded request, and the original parser consumes the complete recorded response. All 423 checks and observations must exactly reproduce the original report. No native executable is launched during this recorded-data verification.

The complete gzip archive is split into two canonical base64 files. Its SHA256 is `82d0fdd24449fcd9bea4caeb3d76a45c9e07afb0726ace75597e8d9ef74ffd4e`. The raw records, failed-free process terminals, original prepared README and every frozen source are inside it. The report and stream receipts for an actual fresh recovery are also provided under `evidence/`.

## Execute the finite matrix again

Supply the exact admitted executable explicitly; it is not embedded in this small evidence package:

```sh
python -I -S -B execute.py --control /tmp/functional-nine-new-control -- \
  python -I -S -B run.py \
  --binary /absolute/path/to/heptatorch \
  --sha256 7cf5f7b088a2a97d7515bbf910b5addaa547e145ded6d74b8c84e6580c887bae \
  --matrix-sha256 77d27a56a1e82b7a797c59d8b1a10cef44cbb6adb94ea9513db0f8d6bf06876a \
  --output /tmp/functional-nine-new-actual
```

The existing evidence remains immutable. New runs must use fresh directories and record their new physical identities.

This result qualifies only the stated finite Python-to-native cases. It does not qualify the complete source33 gate, original35 suite, global ownership induction, default runtime, unrestricted operation domains, or a complete PyTorch rewrite.
