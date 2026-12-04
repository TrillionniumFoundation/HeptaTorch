# Native F32 absolute-value differentiation

Command `3/26` now records a native first-order F32 absolute-value graph when
its input requires a gradient. Private graph operation `54` retains the input
Storage/Version dependency, computes its sign in HIA, and emits an owned
contribution into the ordinary reverse engine. The forward operation preserves
the existing exact sign-mask kernel and allocates independent output storage.

The derivative computes the exact CPU words for `seed * sign(input)`. Its native
word function preserves the sign of zero contributions and the payload and sign
of quieted seed NaNs; an infinite seed multiplied by a zero sign produces the
CPU indefinite word `0xffc00000`. Registering this one-to-one graph edge for a
direct owned contribution prevents a synthetic initial positive zero from
discarding a negative zero. Existing `mulf`, `addf`, square and round numerical
kernels remain unchanged.

## Actual execution

The exact combined854 parent source is
`87e459f0db0b18aa3e1f3b0fb752dc16c51e97b1a606f9a7fcba45bcbcc580e7`.
The new image contains 857 native functions in 16 freshly compiled units.
Two cold builds match all 16 object digests and ELF
`7379b76203b8e80e457c6b2179cc520ef9ac0aa779556e73bb86a46532cf841c`.
The source SHA-256 is
`86d151bf0ebd00cb4ec49eed4bfa29868f33a1d32705d82f92b1c23e6227721f`.

The locked official Torch 2.15.0 CPU oracle passed all eleven provenance checks.
The same native image passed:

- 390 differentiation cases and 906 seeded backward rounds, including clearing
  and rematerializing gradients, repeated accumulation, scalars, empty tensors,
  rank 0–4, boundary lengths, and large vectors.
- All 324 ordered pairs of eighteen exceptional input and seed words, both as
  scalar cases and in rank-two, rank-three and rank-four batches.
- Thirty square/abs, abs/square, abs/abs and two-branch graph compositions,
  including released public intermediate handles and owned incoming values.
- Two retained backwards followed by final release; the next backward returns
  the original released-graph status 10. Mutating the saved input returns status
  6 and preserves the entire committed owner. Mutating only the output succeeds.
- Real address-space allocation failure, complete owner rollback, restoration
  of the exact original OS limit, successful repetition of the identical frame,
  and a successful backward with a noncanonical NaN seed through that result.
- The unchanged original round corpus: 120 cases and 194,602 complete words.

The run retained 12,106 native request/response frames. Terminal native audits
show no valid tensor descriptors or live Tensor, Version, Saved or gradient
Hold objects. Complete evidence, both cold builds, the exact parent and the
first compiler refusal are retained under
`validation/abs-autograd-20261204-a686`. The initial compiler refusal arose from
reused SSA names in a new block; renaming those variables produced the executed
source above.

The current API supports the parent's contiguous, zero-offset F32 profile on
Linux x86-64 CPU. F64 differentiation, arbitrary strided abs, higher-order AD,
out/in-place overloads and complete declaration acceptance remain work items.

## Reproduce

```sh
python3 -I -S -B tools/current_runtime/opt_in_abs_f32_autograd/project.py \
  --parent-source "$PARENT854/aggregate.hepta" --output "$ABS_AD"
python3 -I -S -B tools/current_runtime/build.py \
  --manifest "$ABS_AD/source/manifest.json" --source-root "$ABS_AD/source" \
  --compiler "$COMPILER" --linker "$LINKER" --output "$ABS_AD/native"
ATEN_CPU_CAPABILITY=avx2 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 \
  "$TORCH_PYTHON" -I -B tools/current_runtime/opt_in_abs_f32_autograd/qualify.py \
  --repository "$PWD" --build "$ABS_AD/native" \
  --parent-build "$PARENT854/native" --parent-source "$PARENT854/aggregate.hepta" \
  --install-report "$INSTALL_REPORT" --output "$ABS_REVIEW"
python3 -I -S -B tools/current_runtime/opt_in_abs_f32_autograd/verify_evidence.py \
  validation/abs-autograd-20261204-a686
```
