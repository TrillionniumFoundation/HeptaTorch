# Native F16 and BF16 reciprocal

This extension implements CPU out-of-place `reciprocal` on command `3/17`
for F16 and BF16 tensors. HIA owns the numerical kernel, logical traversal,
output layout, allocation, and object lifetime. The application executes no
Python, Torch, host math function, or external numerical library.

## Implementation

The native kernel widens each 16-bit value exactly to F32, divides the F32
representation of one by it using the existing native `divf`, and rounds the
result back to the input dtype. Zeros produce signed infinities and infinities
produce signed zeros. The output has independent Tensor, Storage, and Version
objects and uses the existing pointwise output-layout rules.

F16 NaNs retain their sign and payload while setting the quiet bit, in both
vector and scalar portions. BF16 vector portions produce `0xffff`, while
scalar tails produce `0x7fc0`. The actual contiguous iterator extent and
physical output position determine vector/tail membership, including dense
permutations.

The fixed upstream
[reciprocal kernel](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/native/cpu/UnaryOpsKernel.cpp)
and [AVX2 reduced-precision vector implementation](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/cpu/vec/vec256/vec256_16bit_float.h)
define the reference operation and conversion order. The actual independent
Torch observer must confirm every output byte; source inspection does not
substitute for that execution.

`reference.py` calculates reciprocal values using integer quotients,
remainders and ties-to-even rounding. It first rounds the exact reciprocal
to F32 and then to the target format. It separately verifies that direct
rounding and rounding through F32 agree for every non-NaN 16-bit input.
NaN payload expectations come from actual Torch results. The pure-reference
entry point also checks signed zero, infinities, overflow and halfway cases.

## Qualification entry point

```sh
python3 -I -S -B tools/current_runtime/opt_in_half_reciprocal/ci.py \
  --prepared-runtime /absolute/path/to/fixed858 \
  --oracle-python /absolute/path/to/pinned-torch/bin/python \
  --install-report /absolute/path/to/pytorch-install.json \
  --output /absolute/path/to/new-half-reciprocal-run
```

The driver verifies pinned parent/source/compiler/linker bytes, runs source
mutation controls and an independent reference-only probe, cold-builds the
candidate twice, requires all sixteen objects and ELF to match, and executes
the complete numerical/ownership matrix. It preserves stage argv, exit codes,
stdout/stderr, raw oracle input/output streams, wire frames and failures.
The output directory must be new and outside the checkout.

The required matrix contains 4,604 cases and 806,422 elements: 374 complete
ownership cases and 4,230 scalar-tail batches. Both dtypes execute all 65,536
encodings in vector chunks and again in batches of at most 31 elements.
It also covers rank zero through four, empty tensors, the 262,144-element
constructor limit, 76 preserve-cast geometries per dtype, dense permutations,
NaN payloads, vector/tail boundaries and signed zero.

Each full case verifies exact physical and logical bytes, shape, strides,
input immutability, fresh Storage/Version, and output survival after all input
handles are released. The original fixed parent must refuse the same new
request. A successful prefix followed by an invalid suffix must roll back
all owner/allocator changes. Each dtype independently reaches a real OS
allocation failure under `RLIMIT_AS`, then succeeds with the identical
request after restoring the limit. Same-frame reciprocal chains, stale
tokens, complete owner cleanup and eight original-operation regressions
remain mandatory.

## Source composition

The standalone source projects from fixed858 to 861 functions in sixteen
translation units. `apply_extension(parent)` accepts a composed source only
when all thirty native dependency bodies match their exact pinned bytes.
It wraps the original unary dispatcher, adds the two native functions, and
proves the complete inverse. Duplicate projection, collisions and dependency
changes are rejected before compilation. Existing other-dtype and other-op
requests continue through the original dispatcher.

`qualify.run(..., source_admission=...)` supports a separately verified
combined image. It retains the fixed original-parent execution and every
numeric, lifetime, error, rollback and resource assertion. The integration
coordinator must separately bind the candidate's entire composed source.

## Recorded status

The pure integer reference and Python syntax checks have executed. Native
cold-build and locked-Torch qualification results are recorded separately
after actual execution; the presence of a kernel or CI entry point is not a
native PASS. This component supports the current bounded Linux x86-64 CPU
forward interface. Half differentiation, mutation/out variants, other
backends, and the complete PyTorch declaration and subsystem contracts remain
part of the overall rewrite. Canonical completion credit is unchanged.
