# Binary64-parameterized F32 LeakyReLU

This layer adds selector **65541** and graph operation **62** to the exact
927-function predecessor. It implements out-of-place F32 forward and first
backward for rank 0 through 4, preserving the original binary64 negative slope
in the graph. The resulting layer contains 933 HIA functions and 17 native
objects.

The current layer source is
49f8dfda01aa293461e2d19765868ad1185ff1fc579ea6a0266638ac783320ce.
Its cold-built ELF is
a481da0ff1b5b398b5f2f07274bf091466513bec59372c36c9572f21d10d7606.

## Recorded validation status

| Check | Recorded result |
| --- | --- |
| Source admission and exact inverses | PASS; 101 source rejection controls |
| Current 933-function cold build | PASS; 17 native objects |
| Isolated broadcast-seed regression | PASS; 54/54 fixed gradients match locked Torch |
| Prior implementation on the same 54 cases | 24 numerical mismatches reproduced |
| Original 9,672-case full run | Incomplete: the declared 1,800-second child deadline terminated it |
| Independent 216-case broadcast matrix on the prior layer | FAIL in a zero-stride view's root gradient, after its retained view gradient matched |
| Full qualification of the final combined runtime | Pending the independent view-gradient and Half/BF16 owner repairs and the complete shared-image rerun |

These results have different scopes. The source controls do not execute the
runtime. The 54-case targeted regression closes the new operator's
broadcast-seed NaN selection defect. It does not replace the original
9,672-case matrix or the independent 216-case matrix.

The 216-case failure also exposed a pre-existing view-backward problem. It was
reproduced on the original 927-function image using view.backward directly,
without LeakyReLU: a 17-element zero-stride view received eight copies of NaN
0x7fc6f56d followed by nine copies of NaN 0xffc000ef. Its retained gradient
matched, but the native root gradient selected 0xffc000ef while locked Torch
selected 0x7fc6f56d. Upstream as_strided backward reduces expanded axes with
sum before scattering. That general view-gradient repair is maintained in its
own component and must be included in the final combined image.

The 9,672-case observer and the 216-case observer remain byte-for-byte unchanged
after these failures. The execution budget in ci.py is now 3,600 seconds for the
large qualification stage and 1,800 seconds for the other stages. Waiting for
the shared oracle lock occurs before the child execution deadline starts.

## Wire and parameter domain

Use the existing eight-u64 record format:

    (3, 65541, input_handle, negative_slope_binary64_bits)

The selector is compared as a complete 64-bit word. High bits on selector
65541 do not encode the slope. The pre-existing selector 65537 continues to
accept its own finite F32 slope encoding in the operation word.

For example, encode the binary64 parameter 0.01 without converting it to F32
in the caller:

    slope_word = struct.unpack("<Q", struct.pack("<d", 0.01))[0]
    request = (3, 65541, input_handle, slope_word)

A slope word that resembles a request-local handle reference is still a raw
binary64 parameter; the input handle retains the normal reference semantics.
Graph node word 22, descriptor byte 176, stores the original slope. The
descriptor remains 672 bytes.

Finite magnitudes greater than the binary64 representation of F32_MAX are
rejected before rounding, including on empty input. Infinities and NaNs are
accepted. Accepted finite values convert with round-to-nearest, ties-to-even.
NaN conversion preserves the sign and high payload bits and sets the quiet
bit. The input tensor must be F32.

## NaNs and the locked CPU kernel

The reference is the locked CPU wheel **2.15.0+cpu**, git
**d0f2af8b66b20da4baa50644c0cd3f887a2eae2e**, with AVX2 and one thread.
The repository's upstream source snapshot
31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457 is a separate source identity.

The scalar positive-input backward branch preserves its incoming word.
The vector branch multiplies by one and quiets a signalling-NaN seed. When a
nonpositive input causes a NaN slope to multiply a distinct NaN seed, the
locked kernel's operand selection depends on its iterator path:

| Backward inner input stride | Backward inner seed stride | Vector-prefix NaN selection |
| --- | --- | --- |
| 1 | 1 | Slope in the first eight lanes of each 16, seed in the second eight |
| 0 | 1 | Slope in the first eight lanes of each 16, seed in the second eight |
| 1 | 0 | Seed throughout the vector prefix |
| 0 | 0 | Scalar path; seed |

Scalar tails select the seed. Other noncontiguous inner strides take the scalar
path. The HIA helper derives the coalesced inner extent and coordinate from the
actual strides and preserves the input-first, incoming-gradient-second
iterator order. Forward uses the existing pointwise output layout and
preserves the observed scalar-broadcast input behavior. Zero multiplied by
infinity produces the observed negative indefinite NaN.

The original 3,792-case Torch-only probe covered 48 binary64 slopes across 79
shape/input-family combinations. A second 216-case probe added broadcast
inputs and seeds. These probes are observations of the locked CPU wheel;
neither is presented as native qualification.

Primary sources:

- [CPU activation kernels](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/native/cpu/Activation.cpp)
- [Vector and scalar CPU loops](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/native/cpu/Loops.h)
- [as_strided backward](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/torch/csrc/autograd/FunctionsManual.cpp)

## Source transformation

project.py reconstructs the complete 927-function predecessor from fixed858,
checks every pinned dependency, and applies the extension. Six functions are
added; five existing dispatch, saved-input, and gradient-ownership hooks change.
All other 922 predecessor function bodies remain byte-identical. The complete
933-to-927 source inverse is verified.

The broadcast-seed repair changes only native_parameterized_leaky_phase
relative to the prior 933-function source
079bc0a2485552bd1d0577efa11f5987ab3b50ce96ae9dcc98c69fe600b8f702.
Its complete source inverse to that prior candidate is also verified. The
generic gradient accumulator is unchanged by this layer.

The exposed projector APIs are project(fixed858), predecessor(fixed858),
apply_extension(complete927), verify(fixed858, candidate), and
verify_inputs(repository). Both qualification observers accept an explicit
source_admission callback so the final combined runtime can be admitted under
its real source identity.

## Required complete matrix

qualify.py declares 9,672 cases, including 4,730 successful backward cases,
996 expected forward refusals, and 732 explicitly retained view-gradient
cases. Its 78 runtime controls cover preserved operators, raw parameter words,
atomic rollback, saved-input versions, retained lifetime, repeated backward,
fanout, output mutation, dtype and selector refusal, stale handles, real
allocation refusal and recovery, and predecessor refusal.

broadcast_phase/qualify.py separately requires 216 cases, 216 successful
backward calls, 216 retained-gradient comparisons, and 1,080 expected frames.
It preserves the original 9,672-case denominator.

The final combined gate must run both unchanged observers on the same corrected
native image, alongside the inherited integration suites and the independent
owner and view-gradient checks. A cold build or targeted pass alone does not
satisfy that gate.

The source and compact reports for this completed repair step are in
evidence/phase-fix-20261208/. Its manifest identifies every included original
report, source snapshot, failure record, and exact byte hash. The compact
bundle covers those listed records; the full original run directories remain
preserved for the final complete execution archive. DESIGN.md is the original
pre-qualification design record and is retained as a historical input.

This component does not claim completion of the full PyTorch rewrite.
