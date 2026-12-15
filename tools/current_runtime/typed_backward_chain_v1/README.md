# Bounded native multilevel typed backward (221)

This package extends the exact 2043-function combined parent with a true op44 parent chain. It keeps the complete parent source inverse and all original 220 functions unchanged. It adds 26 functions and changes the dispatcher, descriptor fallback, tagged Tensor-release gateway and graph-release gateway. The resulting source contains 2069 functions and partitions into 38 units (36 runtime units plus two auxiliary units), with 120 complete native artifacts.

## Current exact source

- Parent HIA: `d2dcab4179fcd712bcffe687687920227e40cc482f738e9a5e70043dc639518b`.
- Current HIA: `3ccf2f4fe3d65179213d76ce161c9f3be2df52baffc017bbac2ec763f18f5296` (6,480,370 bytes).
- Source functions: 2,069; native compilation units: 38.

This version includes the final-edge release correction from commit
`37d1a9b8f3ac38d4bcbe1750f166b31fd2801e02`. A tagged Tensor is released while
its immediate parent is still live; the original graph-edge and metadata-Hold
cleanup follows. This order preserves the parent checks needed by the Tensor
validator. It also retains the first-gradient singleton-stride correction.

For the standalone complete source and native build, use
[`autograd_v1/build.py`](../autograd_v1/README.md). The original historical
qualification builder below remains available for its separate ancestry checks.

## Bounded contract

Opcode 221 accepts Half and BFloat16 leaves and views with rank 5 through 64, nonempty positive-stride contiguous nested visible intervals, maximum leaf size 262144, and chain depth 1 through 64. The leaf has offset zero and exactly its logical 2-byte data allocation. The independent seed has the same dtype, shape and number of elements and finite values. Only retained-graph backward is admitted. Repeated accumulation may overflow to signed infinity; finite seeds do not imply finite accumulated gradients.

Each view records its actual immediate parent in descriptor byte 48, while its independently retained ViewInfo still identifies the ultimate leaf at byte 640. A graph-owned 64-byte Hold in byte 272 records the tag, self/parent incarnations, depth and leaf. Every backward validates every actual edge, incarnation, shared Storage/Version and nested visible interval. Publicly released intermediate Tensors keep their geometry while a real incoming edge exists; the existing graph collector reclaims them and the metadata Holds at the final edge release.

The 220 gradient binding, Version bump, two-byte accumulation, clear, public retention and release bodies are retained through complete inverse derivations. The 221 first-publication path additionally copies the complete leaf stride vector into the fresh private gradient geometry before its first Version bump and binding. This preserves large positive singleton strides, as observed in all 132 supported fresh reference cases and 2132 gradient snapshots. The complete corrected 220 body is recovered byte for byte by the declared inverse. The later graph-release correction changes the shared graph release gateway and adds two functions; the parent-source inverse checks all these changes.

The source does not implement low ranks 0 through 4, arbitrary operators, unrestricted view geometry, non-retained graph execution, optimizers, or complete PyTorch training. Every finite runtime claim needs actual native execution and full physical replay on this exact current source.

## Build and qualification

Run `build.py` with `--parent` pointing to a complete actual common2043 `native/runtime.hepta`, the fixed compiler and linker, a repository containing every fixed source dependency, and a new `--output`. The builder fully binds the current 2043 parent and all ancestors before and after the cold compilation. It checks every one of the 120 complete current artifacts. Use `tests/typed_backward_chain_v1/build_binding.py` to compare two independent outputs and rebind their complete ancestry.

The test package executes all 148 fresh cases, every late transaction rollback, all 17 snapshot fields, all real parent/metadata Holds, gradient accumulation/clear, private intermediate/leaf lifetimes, final reclamation and complete original raw replay. Its separate `run_original136.py` reruns the entire original 220 numerical and physical gate on the same current image without changing original inputs or numerical predicates.

## Complete2069 execution and original records

The corrected2069 image now has a complete same-image native148 and inherited136 qualification. The 148-case gate executes 706 backward calls and 706 late-failure rollbacks; all 630 chain holds are reclaimed. The unchanged 136-case gate executes 460 backward calls and 460 rollback checks. Both complete raw readers pass. The two cold builds and all 120 bound artifacts before and after execution are identical.

[Complete qualification, original archive, process authority and publication records](../../../evidence/typed-backward221-complete2069/README.md) retain 7,461 original files and 712,827,593 raw bytes, including earlier failed attempts and all 116 recorded Git process streams. The archive has been pushed and read back. This finite2069 result does not transfer to a successor image or close general PyTorch autograd. The independent CI result is tracked separately.
