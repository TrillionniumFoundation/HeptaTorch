# Opt-in F16 and BF16 CPU abs, explicit AVX2 profile

This separate HIA runtime image extends #141's exact source at wire `3/26`. It
accepts ordinary no-gradient scalars and unit-stride vectors up to 32,768
elements. The scalar path quiets an F16 signaling NaN without discarding its
payload and returns the positive canonical NaN for BF16. Full blocks of 32
vector-path words clear the sign while preserving the remaining bits, including
NaN payload and signaling state. Both dtypes preserve finite magnitude bits,
with negative zero yielding positive zero. A new tensor owns the result.

The exact upstream CPU entry point delegates to a [scalar/vector pair][abs],
and the [loop implementation][loops] falls back to the scalar function for
the remainder. This package reproduces only the pinned PyTorch
`2.15.0+cpu` AVX2 profile with one Torch thread. It does not infer the profile
implicitly or change a canonical runtime, and does not claim parity for
other processor profiles, public half-dtype view construction, general strides,
rank 2+, gradients, in-place or out variants.

[abs]: https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/native/cpu/UnaryOpsKernel.cpp
[loops]: https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/native/cpu/Loops.h

## Reproduce the scope

Obtain #141's [original hosted archive][parent-zip], SHA-256
`98105573a773967c958b5fbebf57164a9dc241bdee032f58569b76d5784ec7fe`, and verify
its digest before extraction. Let `PREV` be the absolute extracted
`heptatorch-recovery-sign-frac/build1`, `ORIGINAL` the absolute extracted
`heptatorch-fixed858/candidate/native`, and `SCRATCH` an empty absolute scratch
directory. Use the exact ABI3 compiler and linker in #141's recovery driver and the pinned
CPU Torch environment and its installation JSON. The following commands run from the
repository root, with original executable bits restored if necessary:

```sh
PKG=tools/current_runtime/opt_in_half_abs_avx2
for i in 1 2; do
  python3 -I -B "$PKG/project.py" --predecessor "$PREV/aggregate.hepta" --output "$SCRATCH/build$i"
  python3 -I -B tools/current_runtime/build.py --manifest "$SCRATCH/build$i/source/manifest.json" \
    --source-root "$SCRATCH/build$i/source" --compiler "$COMPILER" --linker "$LINKER" \
    --output "$SCRATCH/build$i/native"
done
export ATEN_CPU_CAPABILITY=avx2 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
"$TORCH_PYTHON" -I -B "$PKG/qualify.py" --parent "$PREV/native/heptatorch" \
  --parent-source "$PREV/aggregate.hepta" --build "$SCRATCH/build1/native" \
  --second-build "$SCRATCH/build2/native" --install-report "$INSTALL_REPORT" \
  --output "$SCRATCH/half-abs"
for scope in qualify mixed retain seed_layouts; do
  set --
  if [ "$scope" = qualify ]; then set -- --parent-build "$ORIGINAL"; fi
  "$TORCH_PYTHON" -I -B "$PKG/replay.py" "$scope" --repository "$PWD" \
    --build "$SCRATCH/build1/native" --parent-source "$ORIGINAL/runtime.hepta" \
    --install-report "$INSTALL_REPORT" --output "$SCRATCH/replay-$scope" "$@"
done
```

The focused observer checks all 65,536 encodings per dtype both in full vector
blocks and in scalar loops. It also covers empty/scalar tensors, the tail
landmarks, a 32,768-element limit, prior image refusals, input immutability,
output storage independence, real address-space refusal with byte-exact owner
rollback, and replay of that exact request after restoring the limit. Outputs
are verified through both the public wire and independent owner storage reads.
The inherited observers reuse their original assertions and only substitute the
strictly invertible source admission for this exact variant.

[parent-zip]: https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/47457178550/artifacts/15906285752

The focused producer now runs a second, standard-library-only decoder on
the captured wire bytes. To independently check the retained original ZIP
or a half-abs output directory:

```sh
python3 -I -S -B tools/current_runtime/opt_in_half_abs_avx2/readback.py ACTIONS_ZIP_OR_SCOPE_OUTPUT
```

This checks the two candidate ELFs and predecessor identity, matches all
4,422 predecessor refusals to their admitted successor input bytes,
recomputes the 395,260 focused result words, and ties the two recorded
resource refusals and exact retry requests to their output bytes. It does
not perform a new Torch run or replace the producer's physical owner
rollback and inherited matrix checks.
