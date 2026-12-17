# Floating logical_not_ HIA successor

This package extends the existing protocol 60028 action 1 to the four existing
floating storage codes: F32 (0), F64 (4), F16 (5), and BF16 (6).
It uses the real typed loads and stores, native rank-N address traversal,
shared Version handle, transaction Owner and existing Tensor descriptor.
There is no new opcode, foreign arithmetic implementation, Tensor allocation,
or new descriptor field in the mutation.

The actual complete source composition has **2,788 functions**, **9,143,942
bytes**, and SHA256
`fdf7008c06db3fb06f2342570721dafa473e23d8d7ff81d7de5e97760b47fa5b`.
Its actual parent has 2,784 functions and SHA256
`a260dead4cf21196c1badbc7e080c33c835e5250692ad7256f9605d52d0b5d7d`.

## Mutation semantics

The floating scalar operation uses the complete raw floating encoding.
Either signed zero maps to exactly positive one in its own dtype. Every other
encoding maps to exactly positive zero, including subnormals, infinities and
NaNs. F16 and BF16 use distinct positive-one encodings. No host floating
conversion, NaN canonicalization or floating comparison is used.

The complete original rank-N address preflight, nonempty zero-stride overlap
refusal, version-overflow preflight, shared version update and mutation loop
are retained through explicit whole-body derivations. Empty mutations still
increment the shared version once. Nonzero-stride overlap retains the
existing sequential traversal semantics.

The old Bool/I64 tensor entry is retained as
`rankn_inplace_logical_previous_tensor` with only its declaration renamed.
A new dtype/action wrapper selects the floating action-1 implementation.
All old Bool/I64 behavior and floating action-2 bitwise refusals continue
through the entire original body.

This first floating successor retains the original **requires_grad == 0**
admission. A floating requires-grad input returns status 5 without mutation.
The separately collected actual Torch population shows successful
requires-grad logical_not_ operations; these are an explicit remaining
compatibility gap, not claimed Torch refusals. The AD records and subsequent
backward/version investigations are retained for the next implementation.

## Complete source admission

The composer regenerates the entire actual 2784 parent through its original
composer and six complete ancestor inputs. It verifies every inherited
producer byte, every unchanged old function, the whole original public
dispatcher and all complete public handler bodies. The original whole-u64
routing predicate runs unchanged. All fourteen additional read-only
closures and the complete external interface stay unchanged.

Exactly one old function body is replaced; the complete other **2,783**
functions remain byte-identical. Four functions are added: the retained
old-body alias and three floating bodies. Reversing the complete appended
suffix and wrapper replacement restores every original parent byte.

The actual source phase re-read **82** complete inputs and accepted no
change. Four real corrupted candidates were rejected even after rebinding
their whole-source hash: erasing the retained old entry, changing the
floating zero mask, bypassing version preflight, and changing the old
Bool/I64 loop. The frozen lock contains the actual assembled source
identity and complete dependency closure; it contains no predicted ELF.

`evidence/source-admission-summary-v1.json` and
`evidence/source-process-v1.json` record this completed physical source
phase, exit zero, both complete streams and empty stderr.
The full original source-admission report is 3,011,286 bytes, SHA256
`6c20f6cc37309441e181e523a27e9fa13c19d9b13bab864011bc9bc6ee0aa926`;
its original path is retained in the summary. The summary is not represented
as the full original report.

## Complete cold build

`build.py` derives the entire original image16 cold-build driver with
explicit substitutions and a complete inverse. It retains the original
partitioning, fixed compiler/linker identities, fresh-object requirement,
stack/ABI limits, process streams and full before/after composition checks.
Every native unit must be freshly compiled.

The source admission, exact driver preflight and complete cold build are
completed. All **53** native units were freshly compiled; all **54** compiler
and linker processes finished with exit zero, both EOFs and empty stderr.
All **61** portable native-build inputs stayed unchanged.

The actual ELF is **10,559,488 bytes**, SHA256
`8c48e8525e25760f576408852fa7702a629e45faca9a3e8386bf4d98fed3c0ca`.
Maximum stack path is 309,168 bytes; the required stack including the original
4,096-byte reserve is 313,264 bytes. The outer build report records
119.78944050427526 seconds after its initial composition; this is not the
complete end-to-end duration.

The full 80,285-byte native build report and 11,166-byte outer build report
are published under `evidence/`, together with the exact original process
response texts. No compiler objects were reused. The compiled ELF has not
yet completed its numerical native/pure gate, and this build result grants
no AD, backward or full PyTorch qualification. The separate grad-forward
successor continues to address the explicit requires-grad gap above.

Run the full build using the actual ancestor aggregates and exact native
tools:

```sh
python3 -I -S -B tools/current_runtime/rankn_inplace_logical_float_v1/build.py \
  --parent ACTUAL_2784_AGGREGATE \
  --parent2778 ACTUAL_2778_AGGREGATE \
  --parent2777 ACTUAL_2777_AGGREGATE \
  --parent2769 ACTUAL_2769_AGGREGATE \
  --parent2764 ACTUAL_2764_AGGREGATE \
  --parent2699 ACTUAL_2699_AGGREGATE \
  --parent2712 ACTUAL_2712_AGGREGATE \
  --compiler EXACT_STACK_MODULE_COMPILER \
  --linker-image16 EXACT_IMAGE16_LINKER \
  --output NEW_EMPTY_BUILD_DIRECTORY
```

The complete reference and native/pure execution gates remain separate
from this source/build producer. No numerical result from the parent is
transferred automatically to this successor.
