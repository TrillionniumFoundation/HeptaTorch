# Direct-leaf clone strided gradient seeds

This independent HIA successor fixes the observed status2 refusal of gapped and zero-stride seeds in the frozen clone720 population. Its exact parent is clone-retained2622 (source772c108c414f4a4af8cf5925a77630a407720661d9b108bea4e04b6adead934f).

The new selector requires the existing complete direct-leaf clone target validator. It preserves the entire original gradient validator except the final contiguity result. All rank5..64 F32 dtype, live descriptor, Tensor/Storage/Version, external geometry owner, offset/span, shape and reference guards remain byte-identical. Non-leaf clone parents use the original seed validator. The original finite-input check, native retained-gradient copy/add, native leaf contribution, accumulation and final cleanup are unchanged. No Python Tensor arithmetic implements this operation.

The complete old backward function is retained under an alias. A full source inverse recovers all2622 parent functions and every original byte; the successor adds three functions for2625. No wire opcode or action is added or remapped. The direct-leaf path retains opcode60020 with optional retention through60024; future combined60025 routing requires a separate exact source projection and same-image tests.

Build and source proofs are distinct from numerical qualification. The full actual clone720 reference and all original refusals/capture failures are preserved. This source does not claim full PyTorch equivalence, chained clone parents, create_graph, or other dtypes.
