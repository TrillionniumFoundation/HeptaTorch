# Half direct-view square and reciprocal

This module composes direct F16/BF16 strided aliases with the existing native
square and reciprocal extensions. It also repairs their unary iterator extent
calculation for a broadcast scalar. The numerical kernels, allocation,
traversal and ownership execute in HIA; Torch is an independent observer.

## Reproduced interaction failure

The unmodified 869-function composition was built twice with identical sixteen
objects and ELF. An actual native/Torch comparison then failed on F16 square
of a 32-element view with stride zero and element offset seven. The native
output contained `0x7e01`; the locked AVX2 Torch output contained `0xffff`.
The original source, image, raw protocol frames, input/output bytes, failing
case and observer source snapshot were retained before applying the repair.

Both operators passed their independent contiguous/preserve-cast matrices.
A preserve cast materializes a zero-stride input; it cannot qualify an
operator applied directly to the original broadcast alias. This observer
constructs the Half alias directly with command 111 and executes square or
reciprocal on that handle.

## Native repair

`half_mul_inner_extent` models a binary vector loop and rejects an innermost
dimension when both inputs have stride zero. The two unary kernels previously
passed the same input twice. The replacement passes the output descriptor as
the second operand, so the helper sees the unary input and contiguous output.
Zero-stride unary inputs then have the correct vector extent, while gapped
inputs and noncoalescible dimensions retain their original boundaries.

The repair changes one argument in each of `native_half_square` and
`native_half_reciprocal`. The binary helper, dtype conversions, arithmetic,
word kernels and all other native functions remain byte-identical. No new
functions or canonical completion credit are introduced.

The locked upstream
[CPU vector loop](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/native/cpu/Loops.h)
admits a scalar input through `unroll_contiguous_scalar_checks`. Actual Torch
output bytes, including all NaN payloads and scalar tails, are required by the
observer; source inspection alone is insufficient.

`apply_extension(parent)` admits the composed source only when both old
function bodies and all 39 required native dependencies have their exact
pinned bytes. It proves that only the two intended operand references changed,
that the native function inventory is unchanged, and that the complete source
can be inverted to the original bytes. Eighty-five changed/missing source and
duplicate-projection controls must be rejected.

## Complete qualification

```sh
python3 -I -S -B tools/current_runtime/half_view_arithmetic/ci.py \
  --prepared-runtime /absolute/path/to/fixed858 \
  --oracle-python /absolute/path/to/pinned-torch/bin/python \
  --install-report /absolute/path/to/pytorch-install.json \
  --output /absolute/path/to/new-half-view-arithmetic-run
```

The driver pins the fixed source, parent ELF, compiler and linker; executes
the source controls; cold-builds twice; requires every object and the ELF to
match; and then runs the actual observer against the candidate and original
parent. The output directory must be new and outside the checkout. Stage
commands, exit codes, stdout/stderr, raw oracle streams and transport receipts
are retained.

The required numerical matrix contains 844 cases: 211 geometries per dtype,
for F16 and BF16, each exercised by both square and reciprocal. It includes
rank zero through four; true nonzero offsets; zero-stride broadcast; gaps;
overlap; every permutation of selected dense shapes; singleton dimensions;
empty views including the maximum signed-64-bit element offset; vector/tail
boundaries; and every NaN encoding through both contiguous and gapped aliases.
Dedicated NaN broadcast cases cover lengths 31, 32, 33, 64 and 65 and
multidimensional coalescing boundaries. Every finite/non-NaN output also passes
the respective independent exact-integer arithmetic reference.

Every full case checks shared input Storage/Version, physical and logical
bytes, exact result shape/strides, fresh output ownership, input lifetime
after the backing handle is released, output lifetime after all inputs are
released, stale handles, and transaction rollback. Four additional controls
mutate the backing storage and verify that the view sees the new version,
old outputs remain independent, new outputs use the mutation, and a failed
mutation prefix rolls back. Four real `RLIMIT_AS` failures use gapped input
views, verify unchanged owners, and require the identical request to recover
after the limit is restored. All twelve native/parent/resource transports
must terminate successfully.

`qualify.run(a, source_admission=...)` permits a separately verified shared
integration image. The coordinator must verify its entire composed source;
all 844 numerical cases, ownership controls, real allocation failures, original
parent refusals and oracle provenance checks remain mandatory.

## Status and scope

The repaired standalone 869-function composition completed its full native
and locked-Torch qualification. The final run explicitly checked encoded
storage offsets, including tagged empty offsets, input dtype, and shared
Torch/native version counters. Its 844 cases covered 77,528 output elements;
41,000 non-NaN words also passed the independent exact arithmetic references.
All four mutation controls, four real allocation-failure/recovery controls,
85 source rejection controls and eleven oracle provenance checks passed.
The twelve completed transport receipts contain 18,824 physical frames.
Two cold builds produced identical bytes for all sixteen objects and the ELF.

The complete [execution index](evidence/index.json) binds source
`701a9aa190b6580ced8dbbb7000527f31ef11fbdcb103553ac699e577c653075`
and ELF
`55e0cd85c5aa7cdc41fd15ff104cc5431a00bef4a77186bf7f175e02ba8f32d9`.
It also records the original failing source and ELF. The multipart archive
retains 447 files and 141,859,830 uncompressed bytes: both original cold
builds, the actual failed request/response streams, the final repaired run,
both repaired cold builds, every native object and ELF, executed source
snapshots, fixed toolchain inputs, raw oracle streams and transport receipts.
Every archived member's bytes and mode have been read back and checked.

```sh
python3 -I -S -B tools/current_runtime/half_view_arithmetic/evidence/verify_archive.py
```

That command verifies retained evidence and does not rerun the native or Torch
processes. The independent standalone result does not by itself qualify a
larger shared integration image; that image must execute the complete observer
with whole-source admission. This module covers the bounded CPU no-gradient
forward interface for these two operations. Other unary consumers, Half
differentiation and the complete PyTorch declaration/subsystem contracts
require their own evidence.
