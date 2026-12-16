# Direct104: preserve the actual operand layouts during accumulation

This is a new pure mathematical reader after the failed reference run
49726527910 / job153182273594. The frozen
`tests/typed_triangle_direct_layout_v1` producer, all104 recipes, the original
model, all raw observations and the original FAIL remain unchanged.

The original producer actually completed104 public graphs and832 backwards.
The exact-artifact diagnostic49734663547 read all19016 original archive
members and all104 records. Its unchanged original model accepted88 records
and rejected16. The first rejection is input20, Half rank64
`dense_permuted`: the original first layout and all gradient Versions match,
but backward2 contains actual NaN0x7e01 where the original model predicted
0xfe02. The other failures are the same two dense-permutation layouts in
the Half/BFloat16 rank64 finite/IEEE and65536-pattern populations.

## The actual mathematical change

The first gradient is still copied into a noncontiguous dense leaf layout
when required. It still has the actual Version1. Existing gradients are
then accumulated against each new canonical triangular VJP using the
original two operands' layouts.

The original model reordered every incoming contribution into gradient
physical order and inferred vectorization from total element count. This
lost the incoming operand's strides. The original2461 HIA prepare path also
copied an already-bound incoming gradient before choosing the IEEE pass.

At the fixed Torch commit
[d0f2af8b66b20da4baa50644c0cd3f887a2eae2e](https://github.com/pytorch/pytorch/tree/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e),
[AccumulateGrad](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/torch/csrc/autograd/functions/accumulate_grad.h)
uses the existing gradient's in-place addition.
[TensorIterator](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/TensorIterator.cpp)
requires matching operand strides for its dense fast path and checks every
operand while coalescing dimensions.
[Loops.h](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/native/cpu/Loops.h)
uses the scalar loop when the inner strides satisfy neither the full
contiguous condition nor its one-scalar-input variant.
The scalar and vector
[add implementations](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/native/ufunc/add.h)
are distinct. Their whole file identities are retained in source-edits.json.

The new model derives the shared inner extent from the result, existing
gradient and original incoming strides. It uses the original complete IEEE
add helper at the corresponding physical position within that extent.
For shape3x11 with gradient strides1,3 and incoming strides11,1, the extent
is1. A common contiguous suffix remains eligible for its actual vector
prefix; the fix does not label every noncontiguous layout scalar.

## Full preservation and current gate

The complete22512-byte old model is recovered by reversing six explicit
source edits. Only its complete gradients function changes; the full
validator, all original lifetime, Storage, alias, source/seed, Version,
weak-reference and reclamation predicates remain byte identical.
The new file is24005 bytes. The original IEEE helper is unchanged.

The source gate checks all19 CodeType fields with the original typed
constant representation, performs an actual function-code replacement
negative control, tests eight independent layout geometries, and rejects
an overlapping result masquerading as a dense gradient.

The readback first invokes the entire original artifact diagnostic.
It verifies the complete original ZIP/TAR, all source and observation
identities, actual process receipt and all12567 immutable private-Torch
member observations. It then runs every original predicate for all104
records using the new model, including832 backwards and1664 lifetime
phases. All88 previously passing expected rows must remain bit identical;
only the16 exact independently observed rejections may change, and their
layout/Version/extent fields must stay equal. All12 original actual-row
corruption controls remain mandatory.

This gate executes no retained producer, Torch, compiler or native ELF.
Its result is a complete mathematical readback. It does not manufacture the
original skipped private-after check, turn the failed original workflow
into a successful reference qualification, or qualify a native image.
Fresh reference custody and the complete104 plus unchanged3104 and resource
gates remain required on the corrected native image.

The workflow has a complete inverse to the original12668-byte diagnostic
workflow. All original input pins and final diagnostic predicates remain.
The new model/reader/source checker and all actual physical files are
bound, while the original producer identity stays distinct from this new
consumer.
