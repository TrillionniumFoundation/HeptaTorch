# Current F64 SGD NaN propagation

The original current3131 full56 SGD/Saved execution recorded 24 failures. Eight were rejected F64 in-place gradient-zero prefixes. Sixteen were exact logical/storage byte mismatches after a successful SGD call. The existing current3146 source separately addresses the zero entry and its four-byte store.

Complete replay of the original special-value bytes demonstrates that SGD must retain the gradient NaN sign and payload, including when the parameter is also a NaN. For example, original case41 has parameter `7ff8123456789abc` and gradient `fff8000000000000`; the actual Torch result is `fff8000000000000`. The prior HIA value path returned `7ff8000000000000` after its generic multiply/add canonicalized NaNs. The other public fields, including Version, agree.

This successor changes only `f64sgd2971_value`. A NaN gradient returns that gradient word with its quiet bit set. Every non-NaN gradient executes the complete original current3146 value function, preserved under one private alias. All 3,145 other current functions are byte-identical. Public dispatch, rank and layout checks, finite learning-rate validation, gradient binding, SGD mutation and Version updates, Saved Tensor handling, clone and F64 zero_grad are unchanged.

The whole current3146 producer first regenerates its exact parent from all seven ancestors. Full parsing, SSA and call checks then admit all 3,147 candidate functions. The entire SGD value dependency closure has no state writes or external calls. Original source and parent files are compared before and after, and the original3146 source is recovered exactly by the whole-body inverse.

Source admission and a paired build provide no numerical qualification. The unchanged complete56 gate, its original captured reference values, the complete Owner model and raw replay must separately execute on the new native artifact. Full PyTorch replacement and global declaration, derivative and subsystem closure are not claimed here.
