# F32 sigmoid forward expression

The fixed Torch CPU scalar and vector kernels evaluate 1/(1+exp(-x)). The old HIA sigmoidf chose exp(x)/(1+exp(x)) for negative x. Algebraic equivalence does not preserve binary32 rounding. This producer replaces only that conditional numeric tail, preserving NaN handling and the original negf/expf/addf/divf primitives and the separately repaired back_unary VJP.

The parent is the actual cold-built VJP candidate fb2aade9a5370e95e727689f5714fa0ba876cd49563a30314c0d7c2ea4edfd00. Only sigmoidf changes; all other 3334 functions remain byte-identical. Complete original/replacement functions, whole-parent inverse, source/call checkers and the whole official UnaryOpsKernel.cpp are bound. Actual application comparison is required; source admission does not qualify the broader expf or sigmoid domain.
