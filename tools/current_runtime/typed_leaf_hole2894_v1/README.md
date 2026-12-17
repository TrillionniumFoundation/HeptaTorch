# Typed leaf storage-hole mapping — actual2895

## Observed problem and implementation

The fixed Torch source `torch/csrc/autograd/FunctionsManual.cpp` at
`d0f2af8b66b20da4baa50644c0cd3f887a2eae2e` constructs the
`as_strided_backward` result in physical storage and returns the input view.
An output address inside the backing Storage can be invisible in the input leaf.
Such an address contributes to no logical leaf gradient.

The actual2894 baseline reproduced this gap. A Half leaf with shape
`[2,2,2]`, strides `[2,3,4]`, offset `1` and fourteen storage elements
has logical addresses `[1,5,4,8,3,7,6,10]`.
A legal view with shape `[2,1,1]`, strides `[7,3,4]` and offset `2`
reads two holes, at storage addresses `2` and `9`.
The fixed Torch reference completes backward with zero leaf gradients.
Actual2894 creates the leaf, view and two retained clones but returns status2
on the first backward after thirteen protocol frames.

Actual2895 changes only `leaflayout2849_scatter` and retains its complete
old body as `holeleaf2894_previous_scatter`. The full2894 source is
independently recovered byte for byte. All other2893 function bodies,
all top-level nonfunction bytes and the external symbol population remain
unchanged.

The two changes are an additional origin witness before the loop and an
invisible-address edge to the original next-iteration block. Both original
view/seed physical offset checks still execute before decoding. Visible
loads, collision accumulation order, stores, Versions, retained gradient
objects, clear and release remain the original code. No allocator,
capacity bound, arithmetic reduction or public plan interface is added.

The origin witness is **not an arbitrary-memory plan validator**. The
complete existing admission, injectivity predicate and private plan
constructor supply the plan invariants. The only active caller creates
that plan, saves its Hold across the unchanged reduction stages and
releases the same Hold on success. The independent source review records
this precondition explicitly.

## Actual bounded qualification

| Check | Observed result |
|---|---|
| Frozen2894 cold from public2849 source and the original toolchain | PASS;55 objects,56 native processes; full15-input/3-outer-process reader |
| Fresh fixed Torch storage-hole reference | PASS;4 cases and12 backward calls |
| Actual2894 on the new hole population | FAIL;0/4 cases,13 frames,status2;32 captured Owner observations retained |
| Actual2895 cold | PASS;55 objects and56 native processes |
| Actual2895 on the exact same hole population | PASS;4 cases,12 backward calls,172 frames,644 Owner observations,155 unique Owner files |
| Complete2895 source/artifact binding before and after the gate | PASS; all original full-reader assertions preserved |
| Original32,original24 and complete original816 on2895 | Not qualified by this increment |
| Full PyTorch rewrite | Not claimed |

The four cases are Half/BFloat16 crossed with two invisible addresses or
one invisible and one visible address. All original numerical, Version,
physical leaf/gradient Storage, seed canary, retained-object, clear and
eight-table cleanup assertions remain unchanged. Both original supervisors
are preserved through whole-source inverse reports. A first reference
preparation attempt used a singleton stride2 seed, which the unchanged raw
serializer could not reinterpret as Byte. Its source, failure and process
streams remain in the first checkpoint. The final population uses two
hole addresses and preserves the serializer and every numerical predicate.

The baseline failure reader checks every captured Owner byte, both
original observer streams and the complete build binding. The original
observer did not capture an Owner after its failed backward response;
this failure capture therefore makes no new rollback claim.

## Frozen identities

- Parent2894 source:9,461,791B,
  `757e56cd113ddeca31867b8d7380e5e518a00909915476e56298570fe72170e5`.
- Actual2895 source:9,470,918B,
  `c4a4c4b8b57539508907ed06f6470fdb062c9f736bca6765bc9a621947bfc556`.
- Actual2895 ELF:10,891,264B,
  `c61f6d7e965588d22e46f5ed20941fccdfda6f651daee64b482bf69ee55eecdc`.
- Compiler:
  `b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f`.
- Session linker:
  `63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68`.
- Partition:`typed-leaf-hole2895-v1`; prefix:`hialeafhole2895`.

## Complete original checkpoints

`HeptaTorch_Hole2894_CompleteCold_FreshReference_AndNativeFailure_v1.zip`
contains475 entries/405 files and153,553,689 uncompressed original bytes.
ZIP SHA256:
`beb8273bfd6e25bcfecab90ca860dc64bff96722d9da04eb50da0a0f8cdda246`.
Library:
`libfile_fde3_f-33a73db8148881918babbf6d86844b2f_8da960a3c0b48191a74898256d846263`.

`HeptaTorch_Hole2895_CompleteCold_AndNative4_Originals_v1.zip`
contains578 entries/515 files and131,784,183 uncompressed original bytes.
ZIP SHA256:
`0167001e4d391379b2e83c78442220def2d1cf7a0d6b12f19d44d99dd8e5eb30`.
Library:
`libfile_fde3_f-2879e398d62c8191bcc89fb14465be28_8da960a3c0b48191a74898256d846263`.

Both checkpoints have complete member SHA/mode/link readback, ZIP and
gzip CRC/EOF reads, and Library version xattr readback. The second archive
also preserves all four external actual cold/native inputs under an
explicit original-path map. The reference scope is the complete pinned
wheel and three actually loaded members; this increment does not assert
the full17467-file private-environment gate.

## Limits

The unchanged leaf domain remains injective inputs covered by the original
sufficient predicate or the exact two/three active-axis extension.
Views beginning before the base offset remain outside the selected
scatter path. No older816 qualification is transferred to this ELF, and
the earlier interrupted2894 original816 session is not restarted or
reclassified by this new task.

