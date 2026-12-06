# Native F32 gradient multiplication layout

These HIA functions reconstruct the dimension order and coalesced inner loop
used by the pinned AVX2 CPU reference when gradient expressions multiply two
F32 operands. The result selects the observable NaN operand for each logical
element. Finite arithmetic stays in each operation's existing ordered kernel.

`native_gradient_mul_priority` reads the incoming gradient strides and the
saved result's dense output strides. `native_gradient_unary_mul_priority`
first derives the compact strides of the unary intermediate produced from
the incoming gradient; reciprocal uses this for its negated gradient.

The implementation sorts dimensions with the two operands' strides, skips
singleton axes, coalesces compatible dimensions, and calls the existing
`half_mul_float_priority` rule with the actual inner-loop strides, position,
and extent. This preserves the reference's different vector and tail NaN
selection, including noncontiguous and broadcast inputs. It performs no
allocation or owner mutation.

`project.py` binds the existing priority function and every new HIA source
file by SHA-256. Composition adds missing functions and accepts an already
present function only when its complete body is identical. An incompatible
collision fails before compilation.

The helpers are validated through native square and reciprocal observers.
Their numerical scope is first-order F32 gradients, rank zero through four,
the repository's pinned CPU oracle, and its AVX2 profile. This directory does
not grant an independent operator, dtype, accelerator, or full-PyTorch
compatibility claim.
