# Complete current runtime source join (3112 functions)

This package combines the complete table-derived tanh runtime with the original
public opcode60028 logical-not mutation implementation, direct-leaf F64 elementary
AD, and rank 5..64 floating matmul. The added native implementations are retained
as full HIA source bodies. The composer independently reconstructs public3081,
F64 elementary3089, and rankN3082 before combining their complete functions.

The actual source gate passed with 3,112 unique functions, 42 additions, 11
changed whole functions, and 3,059 unchanged base functions. It checks every
function's SSA and block rules, all direct-call arities and the complete call
graph, the original public routing predicates, the production parser, 17
read-only admission closures, and a byte-for-byte inverse to the whole parent.

Parent: 10039892 bytes, SHA256
38e93342621dd71cdfda15a943949c749358c0fd2b814665b660833e60e7f4f5.

Combined source: 10173445 bytes, SHA256
2ae27b3b1516be62b0a5383af6e26752917c11755bc51108cbc716b35fc08e17.

The paired cold builder uses the original compiler and image16 linker and retains
all original build predicates. Any runtime qualification must identify this exact
source and its actually built ELF. The source-only report does not transfer
tanh3070, elementary3089, rankN3082, or application test outcomes to this image.

F64 elementary AD retains its owned direct-leaf, rank 0..4, at-most-256-element
scope. Rank-N floating matmul is no-AD only and supports F32/F64/Half/BFloat16 with
the original bounded work check. High-rank autograd, arbitrary NaN payloads,
universal BLAS rounding equivalence, and full PyTorch rewrite completion remain
unqualified.
