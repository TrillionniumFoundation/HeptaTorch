# Remaining differentiable-view fill blockers

The original fill reference cases **36–39 remain HOLD**. They use Half or BF16
with rank-five shape `[2,1,2,1,2]`, strides `[4,4,2,2,1]`, offset zero, eight
logical elements and a ten-element Storage. An actual differentiable
`as_strided` view of a leaf has `AsStridedBackward0` history. Ordinary in-place
fill must refuse; no-grad fill must preserve that history, modify shared Storage
and increment the shared Version exactly once.

Opcode 204 provides correct Half/BF16 scalar conversion and mutation for its
admitted tensors. Opcode 207 adds the explicit numerical VJP for an admitted
rank-N view geometry. Neither addition creates the required automatic history.

## Concrete current implementation gaps

| Existing function or boundary | Current limitation | Required real work |
| --- | --- | --- |
| `to_strided_view` | Differentiable typed views are refused; legacy AD geometry uses inline fields | Typed rank-N differentiable view construction, retained edge and history ownership |
| `dtype_backward_admit` | Backward admission is restricted to F32 | Typed backward dispatch with exact admitted operation contracts |
| `gradient_new` | Default F32 descriptor allocation | Typed gradient allocation with safe rank-N geometry ownership |
| `gradient_accumulate` | Four-byte F32 loads/stores and addition | Correct typed accumulation and reduced-precision rounding/order |
| `to_view_logical_offset` | Inline dimensions and a four-byte element shift | Rank-N geometry access and dtype-width-aware address calculation |
| `rankn_views_admit` | Requires noAD state and no operation/history | A distinct validated AD-view state and its real lifecycle |
| `u1524_rankn_leaf_state_valid` | Strict nonview leaf state only | View-of-leaf detection and real history-preserving no-grad in-place behavior |

Simply enabling flags, accepting unsupported dtypes, or routing a differentiable
view through a detached alias would leave these invariants unresolved. Such a
change cannot close cases 36–39.

## What 207 resolves

The numeric copy branch of a typed rank-N `as_strided` VJP can return a real,
independent gradient Tensor with exact values and verified ownership. Its
reference matrix includes the original rank-five geometry for all four floating
dtypes and several incoming layouts, without claiming the original graph
construction or in-place autograd behavior.

Future integration must connect this component to actual history and gradient
binding, then verify the complete backward and in-place view lifecycle. Output
overlap/expansion reductions, noncanonical input strides, input overlap
normalization and more general visible-storage relationships are separately
deferred numeric branches. They are not recorded as closed by refusal.

