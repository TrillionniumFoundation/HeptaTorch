# Native nearest-even round

This opt-in projection implements unary operation 27 (`round`, decimal places
zero) in three HIA functions. It accepts F32, F64, F16, BF16 and I64 without
gradient tracking, rank zero through four, canonical row-major strides and any
valid storage offset. It allocates independent native Tensor, Storage and
Version objects. Python constructs the source and independently observes the
locked Torch reference; the executable performs rounding, allocation,
ownership and protocol execution itself.

The IEEE implementation uses integer masks and comparisons to distinguish
signed zero, subnormals, halfway ties, integral values, infinities and NaNs.
Halfway values round to the even integer. F16, F32 and F64 quiet signaling NaNs
while preserving the sign and payload. The frozen AVX2 Torch BF16 path produces
`0xffff` for every NaN encoding, including one-element inputs; this explicit
profile reproduces that observed behavior. I64 copies its words exactly.

The projector accepts only the fixed 848-function preserving-profile source
`7c694aa22f70e7d9ed4f044fce73ad0e56d730b37fd8a38b3c5a3cd4a8165157`.
It inserts one unary dispatch branch, appends three native functions and proves
that reversing those changes reproduces every parent byte. Existing component
projectors and their parent identities remain unchanged.

## Build and execute

Use the pinned compiler, session linker and locked Torch installation described
in `docs/current-runtime.md`. Preserve the actual venv Python path.

```sh
python3 -I -S -B tools/current_runtime/opt_in_round_rne/project.py \
  --parent-source "$PARENT848/aggregate.hepta" --output "$ROUND1"
python3 -I -S -B tools/current_runtime/build.py \
  --manifest "$ROUND1/source/manifest.json" --source-root "$ROUND1/source" \
  --compiler "$COMPILER" --linker "$LINKER" --output "$ROUND1/native"
python3 -I -S -B tools/current_runtime/opt_in_round_rne/project.py \
  --parent-source "$PARENT848/aggregate.hepta" --output "$ROUND2" \
  --expected-build "$ROUND1/native/build.json"
python3 -I -S -B tools/current_runtime/build.py \
  --manifest "$ROUND2/source/manifest.json" --source-root "$ROUND2/source" \
  --compiler "$COMPILER" --linker "$LINKER" --output "$ROUND2/native"
ATEN_CPU_CAPABILITY=avx2 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 \
OPENBLAS_NUM_THREADS=1 "$HEPTA_TORCH_PYTHON" -I -B \
  tools/current_runtime/opt_in_round_rne/qualify.py --repository "$PWD" \
  --build "$ROUND2/native" --parent-build "$PARENT848/native" \
  --parent-source "$PARENT848/aggregate.hepta" \
  --install-report "$INSTALL_REPORT" --output "$ROUND_QUALIFICATION"
```

The actual 851-function image was cold-built twice. All 16 objects and the ELF
reproduced exactly. Source SHA-256 is
`9385ff8bc9b62d11a5ffee6c27dd1f90b024cac53142fc5204a51384231096e6`;
ELF SHA-256 is
`1fba1acb87397a3f97b4fce8efaab42dc8ca35b0bb77d6b1503c027250a6b2b8`.
Its 120 positive cases compare 194,602 elements bit for bit, including all
65,536 encodings of each 16-bit floating dtype, all F32/F64 exponents with
boundary payloads and both signs, ties and neighboring values, seeded random
words, empty tensors, scalar tensors and vector tails. Five real address-space
exhaustions check complete owner rollback, exact limit restoration, successful
replay of the same request and every live result. All eleven original locked
Torch provenance checks passed. The same new ELF separately passed the original
1,093-case common matrix with square backward and 3,648-case logical matrix.

The first qualifier execution completed its positive matrix but then failed an
incorrect new fixture assumption: the parent rejects unknown operation 27 with
status 4 for F32 and status 7 for the other four types. The original failure,
original qualifier and independent raw parent probe are preserved. The corrected
fixture explicitly requires those five observed parent results; no numerical
oracle or native implementation was changed to obtain the successful rerun.

This is a finite CPU profile. Bool, arbitrary noncanonical layouts, decimal-place
arguments, autograd and automatic CPU/backend selection remain outside its
declared scope. It grants no complete schema, derivative or whole-PyTorch credit.
