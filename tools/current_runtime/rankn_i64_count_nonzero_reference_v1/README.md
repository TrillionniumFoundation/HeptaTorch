# CPU I64 count_nonzero fixed reference

This independent reference records torch.count_nonzero on detached CPU I64 inputs of rank 0 through 64. It does not execute HIA or the candidate runtime. The complete old dimension-reduction observer, case generator, contract and derivation are retained under before-158; both new Python files have exact whole-file forward and reverse transformations.

Dimensions are observed separately as None, int, tuple and list. The fixed matrix includes all low-rank subsets, representative high-rank subsets, reordered and negative axes, empty axis tuples/lists, duplicate normalized axes, signed extremes, scalar and empty inputs, C/transposed/gapped/offset/broadcast/overlapping/all-zero-stride layouts, and zero/nonzero/extreme I64 values. The oracle records actual exceptions without generating expected numeric values. No keepdim argument or out variant is claimed.

The exact original 17-field snapshot function is preserved. Success rows include complete output metadata and physical/logical bytes, actual Tensor/Storage relations, output fill/version observations, and the complete unchanged input after output mutation and release. Absolute addresses are not cross-process predicates.

The original exclusive oracle lock, pinned official wheel, source/install/process custody, AVX2 and single-thread environment remain in force. The source gate binds the complete parent observer chain; only the fixed approved request may later execute Torch. Existing opcode 138 already supports a narrower rank <= 4 domain. New opcode 158 is a separate planned rank-N extension; this reference does not transfer any previous native qualification or establish full schema parity.
