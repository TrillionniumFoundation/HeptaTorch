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
tokens, complete owner cleanup and ten original-operation regressions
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

The complete standalone driver passed on 2026-12-06 with the locked live
Torch 2.15.0+cpu reference. Both cold builds produced the same 861 functions,
sixteen object files and ELF. The [execution index](evidence/index.json)
records 4,604 cases, 806,422 elements, 609,734 independent exact-rational
non-NaN comparisons, ten retained-operation regressions, and both actual
allocation failures followed by recovery of the identical request.

The source SHA-256 is
`5974774dd0e8d80c55a42210c589540898ecaf37523d86c69a8b2df8b5f5daa7`;
the ELF SHA-256 is
`4309fed2fda5a71784b822c960b1cd0ddaaa46eb6ec4c4f0090805b214f92428`.
The six completed transport receipts contain 16,628 actual wire frames:
16,464 recorded matrix frames, 160 resource-control frames and four final
session-check frames. The independent Fraction/binary-search reference review
also passed 257,544 comparisons over both rounding paths for every non-NaN
input encoding.

The complete archive retains 232 original files and 95,902,555 bytes,
including raw native/oracle streams, both builds, the original parent and
tools, the exact executed module, and the independent reference review.
Nine parts contain 17,872,338 compressed bytes with SHA-256
`b9af0e2785d3ae0d45ec9de0b580077378828c8473d5aa21a1fd9fa85dff9895`.
Every original file's size, mode and digest was checked by actual readback.
To repeat that integrity check from the repository root:

```sh
python3 -I -S -B tools/current_runtime/opt_in_half_reciprocal/evidence/verify_archive.py \
  --verify tools/current_runtime/opt_in_half_reciprocal/evidence
```

This standalone corpus covers the preserved-cast geometry routes described
above. Direct Half aliases are a separate composition: the
`half_view_arithmetic` extension corrects broadcast vector/tail selection and
requires actual direct-view numerical, ownership and allocation controls.
Its qualification must bind the composed source and ELF separately.

The component supports the current bounded Linux x86-64 CPU forward
interface. Half differentiation, mutation/out variants, other backends, and
the complete PyTorch declaration and subsystem contracts remain part of the
overall rewrite. Canonical completion credit is unchanged.
