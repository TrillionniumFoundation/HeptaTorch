# Bounded native multilevel typed backward (221)

This package extends the exact 2043-function combined parent with a true op44 parent chain. It keeps the complete parent source inverse and all original 220 functions unchanged. It adds 24 functions and changes only the dispatcher, descriptor fallback and tagged Tensor-release gateway. The resulting source contains 2067 functions and partitions into 38 units (36 runtime units plus two auxiliary units), with 120 complete native artifacts.

## Current exact source

- Parent HIA: `d2dcab4179fcd712bcffe687687920227e40cc482f738e9a5e70043dc639518b`.
- Current HIA: `3b58cab4fad1793e15bbd62815c35ec44884972f6656598db9e404fa7b910604` (6,475,044 bytes).
- Composer: `d5b514d1e314f895e57097e0461bd159731d9dfbec721723b7b8104f03cdac57`.
- Complete cold builder: `62a04c7f5ca46bcae3ec0f91f04a591f6f92c07849fbc15a89d3ba74a78ae1b8`.
- Complete 38-unit artifact reader: `118901dfa974a4e21c7e5131750da8240e9cd386cd0aab326d8024c6cec9ce92`.

A source/SSA/whole-inverse pass is not runtime qualification. At this publication the current-source cold builds and numerical native gates are still pending. The earlier source compiled to an ELF, but its outer build failed because the original draft incorrectly expected 37 units; that failed attempt is preserved and is not qualified.

## Bounded contract

Opcode 221 accepts Half and BFloat16 leaves and views with rank 5 through 64, nonempty positive-stride contiguous nested visible intervals, maximum leaf size 262144, and chain depth 1 through 64. The leaf has offset zero and exactly its logical 2-byte data allocation. The independent seed has the same dtype, shape and number of elements and finite values. Only retained-graph backward is admitted. Repeated accumulation may overflow to signed infinity; finite seeds do not imply finite accumulated gradients.

Each view records its actual immediate parent in descriptor byte 48, while its independently retained ViewInfo still identifies the ultimate leaf at byte 640. A graph-owned 64-byte Hold in byte 272 records the tag, self/parent incarnations, depth and leaf. Every backward validates every actual edge, incarnation, shared Storage/Version and nested visible interval. Publicly released intermediate Tensors keep their geometry while a real incoming edge exists; the existing graph collector reclaims them and the metadata Holds at the final edge release.

The 220 gradient binding, Version bump, two-byte accumulation, clear, public retention and release bodies are retained through complete inverse derivations. The 221 first-publication path additionally copies the complete leaf stride vector into the fresh private gradient geometry before its first Version bump and binding. This preserves large positive singleton strides, as observed in all 132 supported fresh reference cases and 2132 gradient snapshots. The only source-body difference from the first 221 source is `tb221_backward`; the full corrected 220 body is still recovered byte for byte by the declared inverse.

The source does not implement low ranks 0 through 4, arbitrary operators, unrestricted view geometry, non-retained graph execution, optimizers, or complete PyTorch training. Every finite runtime claim needs actual native execution and full physical replay on this exact current source.

## Build and qualification

Run `build.py` with `--parent` pointing to a complete actual common2043 `native/runtime.hepta`, the fixed compiler and linker, a repository containing every fixed source dependency, and a new `--output`. The builder fully binds the current 2043 parent and all ancestors before and after the cold compilation. It checks every one of the 120 complete current artifacts. Use `tests/typed_backward_chain_v1/build_binding.py` to compare two independent outputs and rebind their complete ancestry.

The test package executes all 148 fresh cases, every late transaction rollback, all 17 snapshot fields, all real parent/metadata Holds, gradient accumulation/clear, private intermediate/leaf lifetimes, final reclamation and complete original raw replay. Its separate `run_original136.py` reruns the entire original 220 numerical and physical gate on the same current image without changing original inputs or numerical predicates.
