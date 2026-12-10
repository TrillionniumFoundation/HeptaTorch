# Early view refresh for inherited activation entries

This source layer repairs the order of view-history refresh and output allocation in nine complete HIA functions covering SiLU, Softplus, LeakyReLU, ELU, Hardtanh, Threshold, Hardshrink, Softshrink, Hardsigmoid, Hardswish, Softmax and LogSoftmax.

The parent is the frozen 1063-function source `272307f55c8176591fa72ab28c6281107c499c5f9272d905faa454c319b30a14`. The derived source is `7fbba880c187ab1f728eec7460583c7b41f0032da7d9b6c7ce144434ebb8df6a`; it still contains 1063 functions. Every original numerical block and all 1054 unrelated function bodies are retained byte for byte.

For valid parameters, the entry refreshes the existing view before reading or allocating its successor graph node. Refresh failures return through the original failure block. Parameterized entries perform side-effect-free IEEE-754 bit classification before this new step. Finite F64 values outside the existing F32 parameter domain retain the entire original allocation/conversion/error path. Hardtanh retains its existing NaN-bound conversion bypass. Softmax and LogSoftmax validate dtype, operation and dimension first, then reload the descriptor after refresh.

## Executed source checks

The complete candidate was restored through every parent to original800. The source-control job rejected 41 damaged complete candidates through both production readers, for 82 refusals. It interpreted 3084 cases through the actual inserted HIA guard bodies and checked all block argument types and branches. The reports are in `evidence/source-only-v1/`.

These are source checks. This layer has no standalone cold build or native numerical qualification. It is intended for the combined GLU/SELU successor, which must execute its own gates on its exact ELF. No prior executable's results are transferred.

The frozen 1063 full mixed gate separately remains failed at a retained-gradient scenario after 804 completed cases. This refresh layer does not claim to fix that distinct failure. Full PyTorch compatibility remains open.
