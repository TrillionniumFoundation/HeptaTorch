# F32 Hardshrink and Softshrink output layouts

This successor fixes a real layout defect in the immutable Shrink978 component.
The previous implementation copied singleton and empty-view strides into the
output even when PyTorch creates canonical contiguous result strides. For
example, an input of shape `(2, 1, 3)` and strides `(3, 1, 1)` must produce
output strides `(3, 3, 1)`.

The HIA change replaces only the layout call inside `native_f32_shrink` and
adds a private copy of the already verified Hard activation layout helper.
All 977 other predecessor function bodies are identical. Forward arithmetic,
backward formulas, parameter conversion, public selectors 65546/65547, and
graph operations 67/68 are unchanged. The complete source inverse restores
the exact original 978-function aggregate.

## Actual validation

The new source is
`20a4a239beb6782bbec0429f71a338da10ed37231b01937c3c8a3c35bdb13cf9`.
Its native ELF is
`fdbc436a80b214ef3a6be3f81caae7b9d7a6910c6f8b30a641d54cec47222968`.

| Check | Observed result |
| --- | --- |
| Two fresh cold builds | 979 functions, 21 native objects, 44 successful compiler/linker processes; complete sources, objects and ELF identical |
| Same 384 cases on original Shrink978 | 40 output-stride failures, fully retained; forward words, physical output, root/retained gradients and lifetimes still checked |
| Same 384 cases on this successor | All passed against the actual fixed Torch 2.15.0+cpu wheel, AVX2 and one thread |
| Physical capture on each image | 12 real native children, 6,948 frames, 3,441 distinct complete Owner snapshots |
| Pure readback on each capture | Every request, response and Owner replayed through EOF; 2,404,642,560 decoded Owner bytes per capture; the original failure result remains FAIL |

The 384 cases are two operations × 96 geometries × contiguous/broadcast seeds.
They include all rank 0–4 axis permutations in the fixture inventory, dense
and gapped views, singleton strides, overlapping views, zero strides,
channels-last, storage offsets, empty dimensions, and high-offset empty views.
Raw F32 words include signed zeros, signalling/quiet NaNs, and infinities.
The original and successor runs used identical case and captured reference
SHA256 values. All 40 original failures and their successful counterparts are
retained in `evidence/geometry384-20261209/all40-original-layout-failures.json`.

The qualifier executes the existing eleven reference-provenance checks and
the complete installed-wheel custody checks. Each public native exchange
captures both complete physical Owners. The separate reader executes no
native or Torch process and reuses the frozen numerical assertions while
independently verifying framing, compressed bytes and complete physical data.
It does not claim an independently implemented numerical algorithm.

## Reproduce

The parent-source argument is the exact canonical972 aggregate, SHA256
`4abdf7a55b1d9d29c07a1ce3551772b704a7136bc6f66eabf03200aaf502e464`.
Prepare the fixed toolchain and official reference environment as documented
by the repository, then project and build in new directories:

```sh
python3.12 -I -S -B tools/current_runtime/shrink_layout_f32/project.py \
  --parent-source /absolute/canonical972.hepta --output /absolute/shrink-layout

python3.12 -I -S -B tools/current_runtime/build.py \
  --manifest /absolute/shrink-layout/source/manifest.json \
  --source-root /absolute/shrink-layout/source \
  --compiler /absolute/stack-module-compiler \
  --linker /absolute/generator-session-linker \
  --output /absolute/shrink-native

ATEN_CPU_CAPABILITY=avx2 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 \
  /absolute/pinned-env/bin/python -I -B \
  tools/current_runtime/shrink_layout_f32/qualify_geometry.py \
  --build /absolute/shrink-native --output /absolute/shrink-geometry

python3.12 -I -S -B tools/current_runtime/shrink_layout_f32/readback_geometry.py \
  --directory /absolute/shrink-geometry \
  --expected-report-sha256 ACTUAL_REPORT_SHA256 --output /absolute/readback.json
```

This is a scoped F32 layout and first-backward result. The original standalone
1,216-case Shrink result and any combined runtime qualification are not
transferred to this image. Complete PyTorch declaration and system acceptance
remain unfinished.
