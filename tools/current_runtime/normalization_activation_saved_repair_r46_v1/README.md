# Combined normalization / activation HIA repair source — v5

This frozen candidate combines the F32 Welford precision repair, numeric production v10 and cast production v10, followed by the precise mixed-dtype Saved leaf diagnostic repair. The complete native program has 4,319 functions, 63 source units and 81 source files. Original owners, ABIs and all fourteen compiler limits remain fixed.

## Restore and build

    python3 -I -B -S restore_source.py --output /absolute/source-package
    python3 -I -B -S /absolute/source-package/REBUILD_SOURCE.py --output /absolute/reconstructed --build-native

The archive includes all 78 ad4 source files, all fourteen original client files, explicit full-function/unit/client deltas and the pinned compiler/linker. No unpublished host source directory or remote fetch is required. Reconstruction creates the full candidate and client14 plus exact source/client inverses for ad4, all three donors and the previous v4 combined candidate. Use a compatible host for the bundled native toolchain.

The namespace-root REBUILD_SOURCE.py and RECONSTRUCT.py are exact review copies; run the copies in the restored package. The hia/ tree exposes twelve complete before/after original functions and thirty new functions. The client/ tree exposes full before/after files, the v4 client file and the complete method delta. Thirteen other client files are unchanged; all fourteen have complete inverses.

## Explicit v4 → v5 change

All 81 native source files are byte-identical to v4. Only two conditions in _tensor.py::_saved_failure_message change. Native leaf tag 512 identifies a FloatTensor source even when the final output is float64; native leaf tag 6 identifies a DoubleTensor source even when the final output is float32. Complete existing native traces bind both source types to live Saved, Storage and Version records. All other tags, payload length, rank, shape and version checks remain unchanged. No route marker or descriptor mutation is introduced.

## Actual validation of this frozen version

The full cold build passed all 64 processes and independently verified every ELF product and the complete linker input. Its native bytes equal v4, and the original qualifications below were independently rerun using the v5 client.

The complete original 160-case qualification passed 150/160; the same 150 passed the required Owner and fresh replay predicate. Ten float32-to-float64 LayerNorm gradient composition cases remain open at forward cast admission. The full failing population is retained.

The complete original 32-case mutation qualification passed 32/32, with Owner and fresh replay 32/32 and 2,592 numerical fields compared. All eight mixed-dtype input/weight Saved diagnostics now match the frozen reference exactly. The complete v4 150/24 passing rows are preserved.

The frozen plans, reference bytes, workers, tolerances, comparison, Owner and replay predicates are unchanged. See QUALIFICATION_SUMMARY.json and the complete controls/ and qualification/ records. Regression comparison is evidence about those actual rows, not an additional native test.

The separate F64 regression 72 remains open. Results from other versions and regression families are not transferred. This source package does not declare a complete PyTorch rewrite. The subsequent Parameter admission repair is outside frozen v5.
