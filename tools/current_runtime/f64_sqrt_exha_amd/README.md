# Binary64 sqrt for the measured AMD EXHA profile

This component implements the default binary64 `torch.sqrt` behavior observed
with the pinned Torch 2.15.0+cpu wheel, oneMKL 2024.2, and an AMD EPYC 9V74 CPU.
It is a separate pure HIA numerical profile. The mathematical RNE implementation
and its original 9,826 exact Torch differences remain unchanged in
`../f64_sqrt/`.

The public route remains command `3`, operation `11`, dtype `4`, rank zero
through four, without gradients. The original tensor allocator and layout code
are retained, including offsets, gaps, zero strides, overlapping aliases, dense
permutations, empty aliases, and independent output Storage/Version ownership.

## Numerical implementation

The installed library dispatches this host's high-accuracy double square root
to `mkl_vml_kernel_dSqrt_EXHAynn`. The observed ordinary finite path uses an
approximate reciprocal-root seed, a polynomial in the squared residual, and a
split product. Every addition, subtraction, and multiplication in the HIA
implementation uses the existing integer `add64`, `sub64`, and `mul64`
implementations. `widen32` converts the seed. The native image does not execute
hardware floating-point arithmetic, call MKL, invoke Python, or link the
diagnostic C model.

`seed_probe.c` measures the independent hardware RSQRT primitive on every one
of the 16,777,216 positive F32 words in `[1,4)`. It calls no Torch operation.
All 2,048 members of each of 8,192 buckets must produce the same seed.
`packed_seed_probe.c` independently cross-checks every one of the same
16,777,216 inputs using the packed RSQRTPS instruction used by EXHA. Every
packed result must match the captured scalar bucket table.
The resulting 32,768-byte primitive table has SHA256
`bfe0c1a13d19d64e9d49e98acffd3a7ba93f89e6a578f81a9f003c6e174955e7`.
`generate_table.py` losslessly packs five twelve-bit seed significands into
each integer constant and emits bounded decision trees. This table contains
reciprocal-root primitive seeds; it contains no Torch F64 square-root answers.

The rare positive path handles subnormals and the two highest finite exponent
classes. It normalizes the input, constructs an eleven-significant-bit
reciprocal-root seed by integer binary search with exact nearest-even rounding,
performs three refinement steps, and applies a split-square correction. Its
512 possible initial seeds agree with the observed library table; an independent
`math.isqrt` construction checks every seed. No rare-input seed table is needed
by the native code. Signed zeros, infinities, negative-domain NaNs, and NaN
payload quieting retain the frozen RNE helper's envelope.

## Profile admission

`profile_guard.py` requires the actual CPU vendor and model, the complete
`libtorch_cpu.so` digest, Torch/MKL versions, the measured VM CPU detector value,
the selected exported table entry, and the original environment. It also
compiles and executes the independent primitive probe and repeats the full
16,777,216-word checks for both scalar capture and packed verification. It
refuses a different profile before native qualification.

Required observations are `AuthenticAMD`, `AMD EPYC 9V74 80-Core Processor`,
VM CPU value `0`, HA table index `6`, and
`mkl_vml_kernel_dSqrt_EXHAynn`. `ATEN_CPU_CAPABILITY=avx2` and all three thread
environment settings are one. `MKL_ENABLE_INSTRUCTIONS` and `MKL_CBWR` are unset.
The original oracle environment and installed library are unchanged.

The profile guard runs in the qualification host. An application selecting this
native numerical profile must enforce the same admission. The kernel does not
perform its own CPU identification, and this evidence does not establish
equivalence for other AMD models, Intel dispatches, other MKL builds, or other
backends.

## Executable qualification

`cases.py` imports the complete frozen 271-case, 570,348-element RNE matrix and
adds eight cases totaling 50,176 elements. The additional cases exercise every
RSQRT bucket at its first, last, interior, and exponent-scaled positions; both
edges of all 512 rare-input seed bins; 8,192 subnormals; and 8,192 high-exponent
normal values. The original matrix is unchanged.

`qualify.py` requires exact Torch word equality in both logical and physical
output order. It independently computes mathematical RNE words and writes every
deviation to `rne-deviations.jsonl`; these deviations are not renamed or waived
as mathematical RNE successes. Full Storage/Version, source mutation, rollback,
post-release lifetime, inherited routes, chained sqrt, real allocation refusal,
identical-request recovery, and terminal owner checks are retained.

`admission.py` checks all nineteen objects, complete source bytes, executable
bytes, unit receipts, compiler/linker identities, and successful process EOFs
from two cold builds. `source_controls.py` retains the original RNE admission
controls and rejects changed profile dependencies and projections. `ci.py`
requires a strict Torch pass and watches all executed component inputs.

```sh
python3 -I -S -B tools/current_runtime/f64_sqrt_exha_amd/ci.py \
  --prepared-runtime /absolute/path/to/fixed858 \
  --oracle-python /absolute/path/to/locked-torch/bin/python \
  --install-report /absolute/path/to/pytorch-install.json \
  --output /new/absolute/output/directory
```

The eventual execution receipt describes only this measured numerical profile.
It is not a claim that the full PyTorch rewrite is complete.
