# CPU I64 rank-N count_nonzero, opcode 158

This source layer preserves the complete frozen 1,445-function parent and adds six functions. Only the outer command body is replaced. The aggregate has 1,451 functions. The old rank-at-most-four opcode 138, cumsum 155, cumprod 156, cumulative extrema 157, and the singleton-copy component remain byte-identical.

The new bounded wire command supports None, one signed dimension, and explicit signed axis lists, represented as specified in PROTOCOL.md. Inputs are CPU I64 tensors with no AD and rank 0..64, subject to the existing checked rankN allocation and geometry limits. Outputs have canonical C layout, fresh Tensor/Storage/Version ownership, and a direct nonzero-count fill. The count path never uses the singleton value-copy branch.

The fixed official-wheel reference ran exactly 82,274 cases and observed 55,382 successes and 26,892 exceptions. A separate full observation census checked every physical and logical word and all 17 metadata fields, with 20 actual corrupted-observation refusals and two actual positive controls. This does not qualify the HIA implementation. This source layer's own compiler, native and pure results are separate and initially absent.

The SOURCE gate binds all local files and complete ancestry, checks the full original parser and physical partition, reconstructs the exact whole parent, and rejects 20 complete semantic source variants through both inverse and whole function-manifest checks. These are source identity checks; they do not claim execution of the variants. Complete inactive drafts, five whole-body template inverses, and the full project/protocol inverse are retained.

Python frontend/schema routing, out variants, non-I64 dtypes, AD, and whole PyTorch replacement are outside this contract. Whole-schema closure remains 0 / 2590. Allocation failure requires actual complete-operation rollback evidence; no internal allocation point is inferred from a status code.

The full fixed reference observations and source histories are pinned in reference-binding.json. Native qualification is never inherited from the parent, reference corpus, prior finite gates, or a merely matching function count.
