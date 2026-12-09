# Scope of the inherited forward phase calculation

The proposed call is consistent for this component's fresh unary output:

`native_parameterized_leaky_phase(state, output_descriptor, logical_index,
output_descriptor + 128, input_descriptor + 128)`.

It must run after `native_clamp_empty_layout` has installed the actual output
strides. The output and input shapes are identical and both element widths are
four bytes. `logical_index` is the loop's logical row-major index; the helper
uses `native_gradient_axis_coordinate` to recover its axis coordinates.

The actual inherited comparator, SHA-256
`0433270971012b0dd5c2902ecfcd1aaaa12b021c6dd8544336174c378aa96990`,
checks the left stride vector followed by the right stride vector. It skips
zero-stride comparisons, compares signed byte strides, and resolves equal
strides with the axis sizes. Its complete stable insertion-sort implementation
is `native_gradient_mul_axis_order`, SHA-256
`9cb8ee8a4b38fb7abdb94b807a194568432af6416828d39dc0cac1c29286d7b5`.
The phase helper itself is SHA-256
`be7b7a89aed86baaa1bf7af76560c4d8dd86234eb0283b20207b2507764b80ed`.

For a dense preserved output, the input and output non-singleton stride orders
are identical. For an inferred output, `native_clamp_empty_layout` first
chooses the input-only axis order and installs a dense output in that order.
That output has increasing non-singleton strides in the already chosen order.
Putting its strides first in the later phase comparator therefore retains the
chosen order. Singleton-axis ties do not affect the phase: the phase helper
explicitly skips axes with size one. Empty outputs do not call the element
helper.

The phase helper coalesces an additional axis only if both output and input
strides equal the current inner extent times their respective inner stride.
It stops at the first failure, computes the lane position inside this actual
coalesced row, and sets the explicit prefix to `16 * floor(inner_extent / 16)`.
An inner input stride above one selects the scalar/basic-loop rule. A zero
inner input stride with a unit output stride selects the broadcast rule and
phase2. This matches the three branches in the actual forward AVX2 callbacks:
unit output/unit input, unit output/zero input, and the scalar fallback.

Useful nonempty examples, expressed in element strides:

| Input | Actual output layout supplied by the existing layout helper | Phase consequence |
| --- | --- | --- |
| `(33)`, stride `(1)` | `(1)` | First8/second8 twice, then scalar tail at32 |
| `(33)`, stride `(2)` | `(1)` | Basic-loop rule for every element, even if the compiler internally uses SIMD |
| `(33)`, stride `(0)` | `(1)` | Broadcast vector prefix32, phase2 in both halves, scalar tail |
| `(3,17)`, strides `(20,1)` | `(17,1)` | Cannot coalesce rows; each row has its own16-element prefix and one-element tail |
| `(3,17)`, strides `(0,1)` | Dense output in the chosen order | Cannot coalesce the broadcast row dimension with the unit inner dimension; prefix16 per row |
| `(17,3)`, strides `(1,17)` | Preserved `(1,17)` | Coalesces all51 elements in physical order; logical row-major index must be converted to axis coordinates before phase selection |

This proves the parameter mapping and the effect of reusing the existing
layout/order helpers within their current fresh-output contract. It is not a
new proof of every TensorIterator allocation or arbitrary `out=`/in-place
case. The strict probe should retain the padded, transposed, step-two and
broadcast observations, and the complete original integration matrix must
remain the numerical gate. No original helper or global arithmetic source
was modified in this review.
