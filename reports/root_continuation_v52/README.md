# Native HIA Half/BFloat16 low-rank matmul — completed increment

This increment adds same-dtype Half and BFloat16 matmul for ranks 1–4. It preserves the complete original F64 geometry, broadcast, empty-extent and work-bound logic through reversible specialization. Inputs widen to F32, each product and sum uses native HIA F32 operations, and the result rounds once to the requested output dtype. The seven existing F64 helpers remain byte-identical. The public argument change admits only opcode 32 for dtype 5/6. The aggregate has 2,789 functions; this is a source identity, not an operator coverage count.

## Actual validation

Two independent cold builds compiled 54 units and produced 169 identical products per round. The source SHA256 is d1bccbec4311f08cbc1ee7de4878379479da92611d1b42aa8c6e2bcdbf2bd8f8; the actual executable SHA256 is b7917529d37d49de54adacab6bdd4f377d738f74e50098a2e764869854c2a539.

The unchanged 94-case observer recorded 90 passing cases and four setup failures, across 2,154 frames and 4,308 complete Owner endpoints. All 70 supported forward cases passed. An independent integer IEEE model matched all 408 output values across 1,143 contraction steps. An actual fixed-PyTorch execution and separate process-free join then matched all 14 tensor metadata and logical/physical-byte fields for the 70 supported forwards. The original 11 reference-provenance checks and complete before/after records for 17,467 private files and 12,567 official members passed.

The reference also records 18 shape/dtype exceptions and six successful gradient-bearing requests. The native implementation refuses two F64 matmul-gradient cases. Four Half/BFloat16 gradient requests fail earlier in the typed factory; they remain explicitly OPEN and are not counted as successful matmul refusals. The exact original 18,057,893-byte native report is preserved losslessly, including all four failures. Its whole source and the complete numerical reports, launch requests, authoritative terminal records and streams are committed beside this checkpoint.

## Evidence and remaining work

Production source is in tools/current_runtime/typed_matmul2789_lowrank_v1/. The observer, independent model, actual reference and join are in tests/typed_matmul94_*; complete reports are in reports/typed_matmul94_*. These are separate observed executions bound to the source and executable above. The full native raw Owner archive is still being captured; the lossless JSON report does not substitute for it.

This commit also preserves all 1,826 physical originals from the earlier successful branch24 native/pure executions and both earlier pure failures. Its independently restored complete archive and Library receipt are in reports/typed_clone_view2774_branch24_complete_v1/. The separate 214-file fixed-Torch clone/view100 archive has now been fully transferred, checked and independently restored in the cloud with zero original-path reads and zero child processes. The first cloud restoration's final report-name collision is preserved, followed by the exact-script successful restoration at a fresh destination.

Parallel implementation continues on high-rank result publication, Half/BFloat16 gradient-bearing factories, and the empty clone/view leaf-gradient version mismatch discovered by strict fixed-Torch comparison. The whole PyTorch rewrite remains HOLD: no complete declaration, derivative or subsystem closure is inferred from these bounded tests.
