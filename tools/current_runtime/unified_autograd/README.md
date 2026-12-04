# Common CPU runtime with strided round reverse AD

`compose.py` reproduces the established common 853-function CPU source and
combines the independently defined round layout and F32 reverse transitions.
The resulting 854-function HIA application retains all floating axis
argmin/argmax, integer scans, reductions, count-nonzero and existing CPU
operations. Round now accepts valid native strided inputs, and F32 round
participates in first-order reverse AD on the same executable.

The composition checks every original function, declares its four modified
functions and one new backward function, and recovers the entire common853
source byte for byte through an inverse. These source checks are separate
from actual native qualification.

## Build and execute

The fixed 848 preserving-profile parent, compiler, linker, Torch interpreter
and installation report are described in `../unified_round_arg/README.md`.
All output paths must be new.

```sh
python3 -I -S -B tools/current_runtime/unified_autograd/compose.py \
  --parent-source "$PARENT848/aggregate.hepta" --output "$WORK/parent854"
python3 -I -S -B tools/current_runtime/build.py \
  --manifest "$WORK/parent854/source/manifest.json" \
  --source-root "$WORK/parent854/source" \
  --compiler "$COMPILER" --linker "$LINKER" \
  --output "$WORK/parent854/native"
ATEN_CPU_CAPABILITY=avx2 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 \
  OPENBLAS_NUM_THREADS=1 "$HEPTA_TORCH_PYTHON" -I -B \
  tools/current_runtime/unified_autograd/qualify.py \
  --repository "$PWD" --build "$WORK/parent854/native" \
  --parent-build "$PARENT848/native" \
  --parent-source "$PARENT848/aggregate.hepta" \
  --round-parent-build "$ROUND851/native" \
  --install-report "$INSTALL_REPORT" --suite round-cross \
  --output "$WORK/round-cross"
```

The qualifier has separate `round-ad`, `round-layout` and `round-cross`
suites as well as the preserved common CPU and reduction suites. It
reconstructs the entire candidate source, checks the actual cold build,
executes the pinned Torch reference with its original provenance assertions,
and retains native request/response bytes and physical ownership records.
The original round AD and strided layout numeric helpers are reused under
this explicit whole-source admission, with their assertions unchanged.
The previously rejected gradient requests have separate success checks.

## Initial common-image results

The first cold build produced source SHA-256
`87e459f0db0b18aa3e1f3b0fb752dc16c51e97b1a606f9a7fcba45bcbcc580e7`
and executable SHA-256
`3d31019a095464e19eb784f41618907179335a22660a869cd67fadedd54f52ad`.

- `round-cross`: 21 cases, 234 protocol frames. Transposes, offsets, gaps,
  overlapping views, zero strides, empty views and a scalar offset execute
  actual seeded backward through the view to the original leaf. Seeds
  include infinities, signed zeros and noncanonical NaNs. All output words,
  output layouts, leaf gradients, input bytes and terminal owners are checked.
- `round-layout`: the original 476 cases, 8,821 frames and five actual
  allocation-exhaustion/recovery controls pass on this same image.
- An initial `round-ad` process ended with exit137 before a complete receipt.
  Its incomplete files are preserved and do not qualify that suite.

The initial records and complete compressed raw inputs, outputs and build
are in `validation/unified-autograd-base-20261204/`. Every archive member
was read back and checked against its size and SHA-256. Additional operator
derivatives and the complete combined regression remain subsequent work;
these finite cases do not close complete PyTorch subsystem contracts.
