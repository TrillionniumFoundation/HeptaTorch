# Combined normalization / activation HIA repair source

This frozen candidate combines the single-function F32 Welford precision repair, numeric production v10, and cast production v8. Its complete program has 4,316 functions, 63 source units and 81 source files. All original owners, ABIs and fourteen compiler limits are preserved.

## Restore and build

    python3 -I -B -S restore_source.py --output /absolute/source-package
    python3 -I -B -S /absolute/source-package/REBUILD_SOURCE.py --output /absolute/reconstructed --build-native

The source archive includes all 78 ad4 source files, all fourteen original client files, explicit full-function/unit/client deltas and the fixed compiler/linker. No unpublished host source directory is required. The packaged reconstruction creates the full candidate, fourteen clients, and exact source/client inverses for ad4 and all three donors. Use a host compatible with the bundled native toolchain.

REBUILD_SOURCE.py and RECONSTRUCT.py at this namespace root are exact review copies of the packaged entry points. Their normal invocation is from the restored package, as above. The hia/ tree directly exposes nine full before/after original functions and 27 new functions. The client/ tree exposes the complete _tensor.py before/after files. Thirteen other client files are unchanged; all fourteen have complete inverses.

## Actual combined validation

The complete cold build passed all 64 child processes and independently reconstructed linker input. The frozen original 160-case qualification passed 140 cases, with Owner and fresh replay passing the same 140. The remaining 20 are float32-to-float64 clone and LayerNorm gradient cases.

The frozen original 32-case mutation qualification passed 22 cases. All 32 passed Owner and fresh replay. Ten cross-dtype mutation diagnostics remain open. Both complete qualification populations retain their failing overall status. The original plans, reference bytes, worker programs, tolerances, error comparison, Owner predicates and replay predicates are unchanged. See QUALIFICATION_SUMMARY.json and the complete controls/ and qualification/ records.

The separate F64 regression 72 remains open and is not transferred to this candidate. This source package does not declare a complete PyTorch rewrite. Later cast fixes are outside this frozen version.
