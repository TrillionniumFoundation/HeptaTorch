# A common native CPU implementation

This directory composes the previously separate pointwise and integral
implementations into one HIA application. The initial 790-function image
contains F32 square, reciprocal and sign; F32/F64 trunc, floor, ceil and
frac; same-width and mixed F32/F64 copysign with broadcasting and rank-zero
promotion; and Bool/I64 whole-tensor product/min/max and last-axis product.

The unary dispatcher resolves operation22 explicitly: floating inputs call
frac, while Bool/I64 inputs call product. Existing operations retain their
original dispatch bodies. The binary dispatcher validates both public
operands before invoking the selected copysign kernel. All arithmetic,
allocation, layout, ownership and command execution remain native HIA.
Python builds the application and transports independent reference tests.

The original qualification host's locked CPU Torch wheel quieted F64
signaling NaNs in trunc, preserving sign and payload. The default `quiet`
projection retains that verified behavior. Fresh execution of the same
wheel on the recovery hosts instead uses an MKL path that preserves the
signaling encoding. The explicit `--f64-trunc-snan preserve` profile retains
the original generic HIA trunc branch for that behavior; floor and ceil
still quiet signaling NaNs. Both profiles preserve the old component bytes.
Profile selection is explicit and recorded, and is not automatic native
MKL/CPU dispatch. Every selected profile must pass the unchanged live
reference matrix on its actual host. The original failure is retained in
`validation/recovery-core-native-841-20261204`.

## Reproduce the pointwise and integral image

Use the compiler, entropy linker and exact CPU reference environment from
[the current build guide](../../../docs/current-runtime.md). Extract the
fixed base source from its existing Git object; every component is included
in the consolidated repository and is SHA-256 checked by the projector.

```sh
WORK=/absolute/path/to/new-unified-work
mkdir -p "$WORK"
git show e9444902df9878060ab389a70ee957c1b7f4a887:tools/current_runtime/source/runtime.hepta > "$WORK/base775.hepta"
python3 -I -S -B tools/current_runtime/unified_cpu/prepare.py \
  --base-source "$WORK/base775.hepta" --output "$WORK/forward"
python3 -I -S -B tools/current_runtime/build.py \
  --manifest "$WORK/forward/source/manifest.json" \
  --source-root "$WORK/forward/source" \
  --compiler "$COMPILER" --linker "$LINKER" --output "$WORK/build"
"$HEPTA_TORCH_PYTHON" -I -B tools/current_runtime/unified_cpu/qualify.py \
  --repository "$PWD" --build "$WORK/build" \
  --install-report "$PWD/build/pytorch-install.json" --output "$WORK/qualification"
```

For a second cold build with every object and executable hash required,
repeat preparation with `--expected-build "$WORK/build/build.json"` and a
fresh output directory, then build its generated manifest. No previous
application objects are reused.

The initial corrected image was cold-built twice: all15 object hashes and
the executable hash match. Its first live differential executed1093 cases,
95351 input elements and11591 protocol frames, including chained copysign
and rounding, physical Storage/Version decoding, input immutability,
output survival after input release, gradient/layout refusals and stale
handles. The current verifier also checks mixed unsupported copysign dtype
refusals. Original failure and execution records are under
[`validation/unified-cpu-forward`](../../../validation/unified-cpu-forward/).

## Compose spatial operations and first-order AD

`compose_spatial.py` combines the explicitly bound pointwise source with
the exact existing PR117 spatial source. It retains the AD-capable square
implementation, all of its graph/adjoint functions, convolution FMA routes,
average pooling and unsqueeze. Its optional axis projection adds command130
for arbitrary-axis integral product with keepdim. Only explicitly listed
functions may change, and the original predicate dispatcher is retained
verbatim under its new name.

The 811-function spatial/pointwise composition becomes813 functions with
axis product. Every new image requires its own numerical and ownership
execution. Pass `--square-autograd` to the common verifier only for the
composition that includes the spatial adjoint; it then requires real seeded
backward execution and exact Torch gradients instead of expecting refusal.

These are bounded CPU implementations. General layouts for floating
pointwise operators, higher-order AD, full dtype coverage, accelerators and
the complete frontend/system contracts remain separate implementation work.
This common candidate has not replaced the current800 default runtime or
claimed complete PyTorch declaration/subsystem qualification.

## One explicit composition and qualification command

`run.py` preserves each source stage, cold-builds a new native image, and
requires every selected suite to execute that same ELF with the original
eleven locked-Torch provenance checks. It records original stdout/stderr
and failing steps instead of transferring an earlier image's status.

```sh
python3 -I -S -B tools/current_runtime/unified_cpu/run.py \
  --repository "$PWD" --base-source "$WORK/base775.hepta" \
  --profile core --compiler "$COMPILER" --linker "$LINKER" \
  --torch-python "$HEPTA_TORCH_PYTHON" \
  --install-report "$PWD/build/pytorch-install.json" \
  --output "$WORK/combined-core"
```

The `core` profile includes pointwise/spatial AD, arbitrary-axis Bool/I64
product and extrema, current800 repairs and F64 views, F64 unary operators,
and existing six-dtype any/all qualification. Source-only execution is
recorded in `validation/recovery-core-841`; that source receipt is not a
native numerical qualification. The `extended` profile additionally
requires the separately restored132/136/138 and abs implementations and
their qualification files. It produces 848 functions in 16 native units
and requires thirteen numerical/resource suites on one executable. The
count qualifier reconstructs its exact pre-F64 projection, then requires
the fixed F64 projector to produce the complete final source byte for byte.
Both source stages and the complete actual build are checked again after
execution. Missing required stages fail explicitly.

The extended abs suite uses the independently bound
`opt_in_abs/qualify_current800_views.py` successor. The original common
qualifier and its actual first 848 failure remain unchanged and archived:
current800 intentionally accepts six F64 view constructors that the older
component expected to refuse. The successor pins the twelve complete
constructor/ownership functions, retains the original numerical observer,
988-case matrix and real OOM controls, and additionally checks the accepted
views against Torch and their complete native ownership lifetimes. This is
an explicit constructor contract extension, not an altered numerical oracle.

Use `--profile extended --f64-trunc-snan preserve` for the explicitly
qualified preserving profile. The standalone builder defaults to `quiet`.
The required combined CI job first runs `select_trunc_snan.py` under the
locked, isolated Torch interpreter. This reference-only probe checks positive
and negative signaling NaNs, quiet NaN payloads, finite values and signed
zeros across scalar and vector shapes before native compilation. It selects
one of the two existing native profiles, then supplies that same choice to
both independent cold builds. Mixed or unsupported oracle behavior fails
before compilation; an explicit workflow-dispatch policy that disagrees
with the reference also fails. The selected profile and all eleven original
oracle provenance checks are retained in `unified-oracle/trunc-profile`.
Every original numerical, ownership and reference assertion remains in the
full combined qualification. This build-time target selection does not
implement automatic native MKL/CPU dispatch.

Use `--source-only` to perform no native compilation or numerical execution,
or `--build-only` for a cold build without qualification. A second fresh
run may pass `--expected-build /absolute/first/native/build.json`; every
object and final ELF must then match. The output directory must be new and
outside the source checkout. Preserve the venv Python entry path: resolving
its symlink to the system interpreter loses the installed oracle.

The common qualifier accepts `--install-report`. It copies that actual
report and the unchanged source locks into a separate reference working
directory, then invokes the original oracle. No oracle assertion or
numerical comparison is weakened by this path support.
