# Nine small F32 scalar SOURCE reductions

This independent component surveys six fixed final-main64 units and102 explicitly selected F32/Conv/Pool/Concat/Dropout-related definitions. It proposes nine complete function replacements in three units. It does not modify the branch, the compiler, a workflow, the original limits or any runtime test population.

**Measured SOURCE difference:600 UTF-8 bytes and11 assignment instructions.** Block count and function count do not change. There is no native image size measurement, and this component does not claim to close the previously reported93,089-byte text excess.

| Function | Before bytes | After bytes | Removed bytes |
| --- | ---: | ---: | ---: |
| `native_f32_gelu_backward` | 2792 | 2706 | 86 |
| `concat_forward_layout` | 3524 | 3444 | 80 |
| `concat_forward_target` | 2386 | 2283 | 103 |
| `concat_forward_copy` | 3395 | 3290 | 105 |
| `conv2d_tracking_core_r46_v1` | 1256 | 1224 | 32 |
| `native_f32_tanhshrink` | 4217 | 4197 | 20 |
| `capacity_f32_pointwise_parameter_forward_r46_v1` | 37948 | 37906 | 42 |
| `conv_direct_term` | 6092 | 5980 | 112 |
| `conv_first_geometry` | 1176 | 1156 | 20 |

## Exact transformations

The complete before and after function texts and all three identities are embedded in `findings.json`. The candidate full units are under `after/units/`.

Four aliases use only exact unsigned64 identities: `bit.or(x,x)=x` or `bit.or(x,0)=x`, where zero is the preceding exact unsigned literal. Seven unused assignments consist of four in-range unsigned constants and three unsigned wrapping additions. Thirteen unused non-entry scalar block parameters and fifteen corresponding incoming edge operands are removed, including deletion chains whose final values have no remaining uses.

The parser checks complete local SSA scopes, original call signatures, edge arity/types and return types. For every changed body the reviewer verifies the same function header, entry, block labels, branch destinations and conditions, return values, retained instruction order and operands after exact alias resolution. Incoming edges are independently compared by the retained destination parameter names and types. Calls are never removed, reordered or replaced; their argument values are equal under the documented scalar identities.

All buffer/capability parameters remain unchanged. Forty-nine immediately unused buffer parameters found in the selected scope are recorded but are deliberately left in place. No memory or ownership protocol is changed. No floating-point arithmetic operation is folded.

## Source boundary

The original final-source reader is the closed-round producer2025a0a878120c2ff452cd54b8714924f64aac78, input9c4bfeb5ad9f79663e0a5ae1593a5a800f829451 and READY46a36ed19fce903fdd2eebb590e70d1448e9ae67. The fixed observing input3c600 binds the actual source82 identities used here.

The changed units are scan3920v1_16, scan3920v1_19 and silu_inplace_f32_forward_v1. Their complete imports, exports and function signatures are identical; all other functions in those units are exact. Each full unit inversely reconstructs its whole original bytes and passes the original SOURCE size/signature/block/instruction caps.

Unit28 remains entirely unchanged. This component is intentionally separate from the six-entry shared-dispatch candidate and must not be included in that candidate's claim that the other63 units are unchanged.

The full15MB aggregate and other58 units were not read or reconstructed. A future production successor must run its complete current parent SOURCE reader and all ordinary82/64/14/limit gates before adopting these three fixed unit replacements. No old SOURCE or numerical qualification is transferred.

## Review

The bounded author review passed1,099 checks over8 whole inputs totaling3,100,266 bytes. The8 are the fixed observing input, original HIA parser carrier and six complete units. It did not execute CPython, compile, link, run native code, inspect Actions, fetch logs or download artifacts.

Replay API: `Function(entryRaw)()(IO,H)` with `replay_review.js`. The entry completely verifies its fixed program/input/finding and requires a repeated SOURCE review to match the sealed finding bytes.

All files are immutable candidates. Root alone chooses whether to publish and later integrate them.
