# F32 tanh backward: single rounding for the derivative factor

This source-only candidate changes one complete function in exact 3351: `ranknf32nonleafmath_vjp_word`. Its tanh branch computes the factor using the existing pure integer `fmaf(negf(y), y, 1)` and then computes `mulf(g, factor)`. The sigmoid branch, graph, allocator, Saved, Version, Owner, protocols 57/58, and every F64 function stay byte-identical.

The unchanged integer closure implements the fused operation without host float instructions or a binary64-to-binary32 cast. The complete official fixed PyTorch BinaryOpsKernel source is included. Its expression is `a * (1 - b * b)`; source alone does not prove the compiled wheel's contraction. This candidate is motivated by real retained 3351 failures and an independent rounding analysis; it still requires the original 16-case actual execution and full fixed-reference comparison. No expected tensor words enter HIA source and no numerical qualification is inherited.

The producer checks every input, all 3351 SSA bodies, the original 2047 slot ceiling, calls and DAG, and the full parent inverse. Run with `python3 -I -S -B compose.py --parent <exact3351/aggregate.hepta> --output <new-empty-directory>`.
