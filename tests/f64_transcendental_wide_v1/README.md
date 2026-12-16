# F64 broad actual qualification on exact2448

This is a new frozen numerical population, independent of the retained ReLU776 gate.
It does not change the HIA image, any old producer, or an old failure.

The fixed population contains 422 cases and 58,821 logical binary64 elements:
231 scalar cases, 119 vectors, and 24 cases each at ranks2,3,4. Thirty-six cases
have legal nonoverlapping element strides and nonzero storage offsets. Complete
physical padding bytes are retained and checked. The entire original5,882 development
input recipe is included, but its SSA simulation and host math oracle are never called.
Each operation additionally receives 4,096 fixed-seed raw words, 4,096 fixed-seed
bounded inputs, special values and transition neighborhoods. Log includes all2,047
finite exponent fields with four mantissas and both signs, plus129 adjacent words near1.
Unsigned-word neighborhoods around zero do not claim exhaustive signed-subnormal coverage.

Before any actual result was collected, `compare.py` froze a maximum distance of2ULP
for nonzero finite outputs. If either word is a zero or infinity, the entire word
must be equal, including its sign. NaNs must agree by classification; all sign,
payload and quiet-bit differences are separately recorded. Every element retains
both complete words, classification, ULP distance and acceptance. Full histograms
and every failing index are reported. There is no post-observation relaxation.

`reference_suite.py` holds the existing private-prefix exclusive lock across the
unchanged complete installation custodian, new actual Torch collection, and a second
complete custodian run. It requires the original12,567 wheel members and this exact
17,482-file independent private installation. The collector runs in the actual private
CPython, with AVX2 and one thread, and preserves every raw reference blob and process stream.

`native.py` delegates to the complete frozen2448 paired-build reader, including all284
products and92 actual compiler/linker processes, full2436 inverse and every bound input.
The original numerical Observer and Live/Replay implementations remain whole and unchanged.
A separate session mixin adds both complete Owner endpoints to every frame. All result
metadata are exact; input bits, padding, Generator bytes, fresh ownership, input release,
result survival and final release are checked. Numerical mismatches are retained while
the complete lifecycle and subsequent cases continue.

`read.py` starts no process and imports no Torch. It reconstructs every request and
reapplies the complete engine to every original response and full Owner observation.
It checks the full input/record census, all archive EOFs through the original Replay,
complete result histograms and all original numerical failures. A successful replay of
a failed numerical run is explicitly not numerical qualification.

The public native command is `(3, operation, input_handle, 0,0,0,0,0)`, with operation
12exp,13log,14sigmoid,15tanh and literal dtype4. The fixed source and ELF identities are
in `binding.py`. Only the explicitly qualified provided2436 parent mode is accepted.

Example entry points (all output directories must be new):

```sh
python3 -I -S -B reference_suite.py --repository ORIGINAL_REPO --private-prefix PRIVATE --copied-manifest MANIFEST --output REFERENCE_SUITE
python3 -I -S -B native.py --repository ORIGINAL_REPO --build-report PAIRED/report.json --source-package BUILDER_PACKAGE --reference-suite REFERENCE_SUITE --output NATIVE
python3 -I -S -B read.py --records NATIVE --output PURE
```

The source package is outside every frozen original repository and build input tree.
No complete PyTorch rewrite, promoted runtime, backward behavior, or new resource
instruction coverage is claimed by this bounded forward F64 gate.
