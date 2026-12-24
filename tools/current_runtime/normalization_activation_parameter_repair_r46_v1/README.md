# Combined normalization / activation HIA repair source — v6

This frozen candidate combines the F32 Welford precision repair, numeric production v10, cast production v10, the v5 mixed-dtype Saved diagnostic repair and strict F32 Parameter leaf admission. Its complete native program has 4,320 functions, 63 source units and 81 source files. Original owners, ABIs and all fourteen compiler limits remain fixed.

## Restore and build

    python3 -I -B -S restore_source.py --output /absolute/source-package
    python3 -I -B -S /absolute/source-package/REBUILD_SOURCE.py --output /absolute/reconstructed --build-native

The archive includes all 78 ad4 source files, all fourteen original client files, explicit complete function/unit/client deltas and the pinned compiler/linker. No unpublished host source directory or remote fetch is required. Reconstruction creates the full candidate and client14 plus exact source/client inverses for ad4, all three donors and the previous v5 combined candidate. Use a compatible host for the bundled native toolchain.

The namespace-root REBUILD_SOURCE.py and RECONSTRUCT.py are exact review copies; run the copies in the restored package. The hia/ tree exposes twelve complete before/after original functions and thirty-one current new functions. The two admission functions changed after v5 are also shown with their complete prior bodies and current bodies. The client/ tree contains full original/current files and the inherited v5 method delta. All fourteen current client files equal v5; thirteen equal ad4.

## Explicit v5 → v6 native change

F32 Parameter creation already detaches into a fresh Tensor that shares Storage and Version, retains the legacy source identity in descriptor field 64, and can enable gradients before allocating workspace. The prior cast admission rejected these valid leaves.

The repaired workspace helper accepts an empty workspace only for a real live F32 leaf requiring gradients, with owned storage, public references, complete typed Tensor/Storage/Version validation and the existing exact reference-count/metadata checks. All original workspace branches are retained.

A complete leaf-header derivative adds a strict F32 leaf entry and accepts a bounded earlier legacy detach identity after validating the fresh Tensor binding. All existing storage, shape, stride, reserved-field and metadata checks remain. The local32 leaf branch changes only its header call. The collector, generic guards, layout checks, native operation kernels and existing engine bodies are unchanged. No descriptor writes, temporary flags or route markers are introduced.

The complete function, unit, manifest and client inverses are executed by the packaged reconstruction. See evidence/PARAMETER_LEAF_DERIVATION.json and INCREMENT.json.

## Actual validation of this frozen version

The full cold build passed all 64 processes, verified all ELF products and independently reconstructed the complete linker input.

The entire original 160-case qualification passed 160/160, including Owner and fresh replay 160/160, with 6,000 numerical fields compared. The entire original 32-case mutation qualification passed 32/32, including Owner and fresh replay 32/32, with 2,592 numerical fields compared. The ten prior F32-to-F64 LayerNorm composition failures are closed, and every previously passing v5 case is preserved.

Both populations were independently rerun against this native image and the bound client. Original plans, references, workers, tolerances, exact error comparisons, Owner predicates and replay predicates are unchanged. See QUALIFICATION_SUMMARY.json and the complete controls/ and qualification/ records. Standalone donor scores are not used as combined scores.

This claim covers the frozen 160/32 normalization–activation populations. The separate F64 regression 72 and other unclosed PyTorch surface remain open. Other-version regression results are not transferred, and no stopped high-rank or geometry work was resumed. This package does not declare a complete PyTorch rewrite.
