# Combined rank-N F64 math and retained nonleaf gradients

This source composition uses the complete fixed2478 retained-gradient source and applies the three exact HIA kernels already authored for the2449 rank-N F64 extension. All5740 authored kernel bytes must retain SHA256 bbb9013a1016c185202801b40aa300254b339d2fc395e2d857f7d039cac4c6da. The two modified parent dispatch/selector functions are unchanged in the2478 retention source; all2476 other parent functions remain byte-identical. The full2478 source is recovered by the inverse.

This combines disjoint changes with the same2448 ancestor. Both complete cold builds must reproduce all products. Source composition and build success do not transfer any numerical, retained-gradient, lifetime or allocation qualification from either parent. The combined2479 image requires fresh same-image regression results before qualification or promotion.
