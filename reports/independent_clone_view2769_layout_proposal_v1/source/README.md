# Independent layout review of the original 2769 numeric100

This package proposes source changes. It does not qualify a new native image.
The original failed native requests and frames remain in their original root
execution directory. This package never edits those inputs or root source files.

## Exact requested population

The original 100 cases and all 140 serialized view geometry payloads are preserved
byte for byte. In particular, case 16 CVCV-transpose retains the second literal
as_strided geometry with trailing strides [1,2]. The label does not turn that
literal request into a mathematical transpose of an already transposed parent.

The predecessor modeled every clone as contiguous and treated a physical storage
offset as its parent's logical flat index. The successor records shape, strides,
storage offset, storage extent, and each logical-to-physical address list. A clone
keeps a logical identity derivative while preserving non-overlapping dense
strides. For other strided inputs it follows the exact fixed ATen
infer_dense_strides stable ordering. A view maps its requested physical addresses
through the actual parent's inverse logical address map.

Case 16's parent clone has trailing strides [1,3]. The unchanged requested view
visits physical offsets [0,2,4,1,3,5]. Its corrected parent logical indices are
[0,4,3,2,1,5]. The affected original cases are exactly
16,21,41,46,66,71,91,96. The independent test executes all 100 finite recipes and
checks the full six-dimensional leaf linear map against 600 basis-vector forward
evaluations. It starts no subprocess and imports no Torch.

## Fixed primary source and existing observation

The actual Torch build is d0f2af8b66b20da4baa50644c0cd3f887a2eae2e, version
2.15.0+cpu, official wheel SHA256
0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3.
fixed-pytorch-source-evidence.json records the complete fixed upstream file
identities, including TensorFactories.cpp and ExpandUtils.cpp.

The package preserves one complete already-recorded actual case from the peer's
160-case reference, with its original full report. The independent read job
1a28332487d-774e-1240 read and parsed all 160 original rows (40,025,696 uncompressed
bytes), then selected the original row without changing it. This read starts no
Torch and transfers no 160-case native qualification to 2769.

The selected shape [1,1,1,3,2] view has strides [6,6,6,1,3], offset 1, and a
16-byte storage. Its actual clone has the same shape, strides, and logical bytes,
offset 0, and a fresh 12-byte storage. The actual reference process is PID3786703;
the later read-only review process is PID3869133. These are separate executions.

## Bounded native proposal

Only two complete functions change against the exact 9,169,473-byte 2769 source:

* cloneview2748_base_structure retains the entire typed clone copy_structure,
  all Owner/Storage/Version/parent predicates, and the count<=256 bound. It replaces
  canonical contiguous layout with explicit dense and nonoverlap proofs.
* cloneview2748_view_contribution retains the complete graph edge/base admission,
  tvjp216 admission, and its existing tvjp213 geometry branch. The widened base
  still requires a dense layout. For noncontiguous bases the resulting gradient
  keeps the actual contiguous logical layout produced by rankn_vjp_geometry_fill.
  Blindly copying the parent's noncontiguous strides into that existing payload
  would reinterpret its values and is deliberately avoided. The predecessor's
  contiguous-base path and singleton stride adjustment remain unchanged.

No checks in tvjp213_admit, the proxy validation, original geometry kernel,
resource ownership, or output validation are removed. This proposal does not
claim general overlapping noncontiguous bases, arbitrary ranks/dtypes, empty-base
support, or a new runtime PASS. It remains separate from root's empty/zero-stride
successor for explicit later composition.

## Complete derivation

numeric-whole-inverse.json preserves the entire old/new recipe text and verifies
both directions against the full numerical harness. runtime-whole-inverse.json
preserves both old/new whole functions and verifies reversal of the entire HIA
source. All 2,767 other functions remain byte-identical.

The first local derivation failed before editing any root file because its
exact recipe extractor included one surplus blank line. Its full source and
execution are retained. derive-and-check-v2.py changes only that extractor
spelling, and its actual isolated execution returned zero. The source proposal
itself was not changed to satisfy a native result.

The packet restores all listed original proposal/evidence files and modes without
reading original source directories. A successful packet restore verifies bytes,
not numerical qualification.
