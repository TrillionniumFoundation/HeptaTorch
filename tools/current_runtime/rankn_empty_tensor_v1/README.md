# Native construction of large empty tensors

This layer repairs two native HIA geometry helpers:
**rankn_wire_geometry_count** and **rankn_geometry_count**. It adds no function or
protocol opcode and leaves every other function body byte-identical.

The prior constructor rejected every dimension above 262,144 before learning
that a later or earlier dimension was zero. That rejected six F32/F64 inputs
already accepted by the fixed Torch reference. A zero-element tensor does not
need storage proportional to its dimensions.

## Exact behavior

The new native scan checks every size and stride against signed 64-bit limits.
It calculates the element-count prefix from left to right with checked unsigned
64-bit multiplication. This ordering is observable in the fixed Torch:

| Shape, with valid explicit strides | Construction |
| --- | --- |
| [0, 2^62] | Accepted, zero elements |
| [2^61, 0, 3] | Accepted, zero elements |
| [MAX_I64, 2, 0] | Accepted; the nonzero prefix fits unsigned 64 bits |
| [MAX_I64, 3, 0] | Refused; the prefix overflows before reaching zero |
| [0, MAX_I64, MAX_I64] | Accepted; the prefix is already zero |

Once a zero has been observed, large later dimensions cause no element accesses
or storage allocation. All dimensions and strides are still validated. A
nonempty tensor retains the original 262,144 maximum individual dimension,
16,777,216 maximum element count, backing-storage extent checks, offset bounds,
dtype domain and rank-64 limit.

The patch handles explicit input geometry. Acceptance by the constructor does
not promise that a later operation can create its requested output strides.
For example, a default contiguous output for [0, MAX_I64, MAX_I64] can still
exceed the signed stride domain. This layer does not relax output-layout checks.

## Actual verification

The tested parent is the complete 1,563-function shared float core, source
38fa97a5dd2dba7c1a21335e83ea44cf404080d26265f74cc5aee04aa712fb4a.
The two-function patch has source
eeb01662eb5904c47e6a81148779f66ded560bc254f6cd40c3c840626ffd7995.
One full cold build compiled all **30** objects and produced executable SHA-256
6185c965d215031060c416e7531951451e5277c7ebf4b14e4259ae61697d83e4.
The increased block population changes the partition count; the build never
reuses a parent object.

The independent test executed all **150** boundary inputs on that executable:

- **90** successful empty constructions across F32, F64, Bool, I64, F16 and
  BF16, including rank 64 and the original six input recipes.
- **60** rejected transactions, including unsigned prefix overflow, invalid
  signed size/stride encodings and the unchanged native resource/rank limits.
  Each failure rolls back an earlier successful constructor in the same
  transaction and preserves every committed Owner byte.
- **84** views retaining their private root after its public handle is released,
  with complete metadata, physical storage, Version, ownership and final
  reclamation checks.
- The original six F32/F64 inputs now execute all **18** neg, abs and sign calls.
  All eleven output fields agree with a newly executed fixed official
  PyTorch 2.15.0+cpu reference.

The actual Torch reference contains 108 accepted and 42 refused constructions.
The remaining **18** reference-accepted inputs are deliberately refused by the
inherited native rank or nonempty resource bounds. They remain explicit scope
differences; this result does not claim that all 150 constructor behaviors
equal unrestricted PyTorch.

The first exploratory patch incorrectly used a signed rather than unsigned
prefix-product bound. Its six original unary cases passed, but the expanded
reference correctly rejected that assumption at [MAX_I64, 2, 0]. The failed
attempt and its source snapshot remain in the execution workspace. The final
HIA uses the unsigned bound and passes the complete population.

The [compact qualification record](evidence/qualification.json) identifies the
actual source, image, reference and native reports. Full process streams and
complete Owner observations remain in the recorded execution directories; this
small record is not an archive of those originals. This standalone qualification
does not transfer to a later integrated executable without running it again.

## Reproduce and integrate

The composer exposes an apply(parent_bytes) function. The caller binds its entire
parent source; the patch requires the exact two frozen old bodies, checks the
explicit source transformation and reconstructs every parent byte by reversing
the patch. This makes it composable after the floating arithmetic, unary and
comparison layers without changing their dispatchers.

For a complete fresh build:

~~~sh
python3 -I -S -B tools/current_runtime/rankn_empty_tensor_v1/build.py \
  --parent /absolute/admitted-parent.hepta \
  --parent-sha256 ACTUAL_PARENT_SHA256 \
  --compiler /absolute/stack-module-compiler \
  --linker /absolute/generator-session-linker \
  --output /new/empty-geometry-build
~~~

The [test directory](../../../tests/rankn_empty_tensor_v1/) contains a separate
actual-Torch producer and a native-only consumer. Use an isolated Python
environment containing the fixed official wheel for the producer:

~~~sh
python3 -I -B tests/rankn_empty_tensor_v1/reference.py \
  --wheel /absolute/torch-2.15.0+cpu.whl \
  --lock /absolute/shared-reference.lock \
  --output /new/empty-reference

python3 -I -S -B tests/rankn_empty_tensor_v1/native.py \
  --binary /new/empty-geometry-build/native/heptatorch \
  --build-report /new/empty-geometry-build/native/build.json \
  --reference /new/empty-reference \
  --output /new/empty-native
~~~

The native consumer accepts a later integrated image only after binding all
actual cold-build inputs, tool outputs and the two exact repaired helper bodies.
It reruns every construction, refusal, view lifetime and original unary case on
that executable. It does not execute a Python tensor model.

Full original35/F64 admission, canonical promotion, general devices, gradients,
unrestricted sizes and complete upstream declaration/system contracts remain
open.
