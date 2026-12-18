# CPU F32 RMSprop arithmetic in HIA

This package adds the missing RMSprop mathematical recurrence as 16 real HIA functions. The pinned 3471-function source has no `rmsprop` or `rms_prop` name. Composition preserves every original byte and appends the helpers, producing 3487 functions. Public optimizer ownership, command routing and state allocation are separate integration work; this component does not change the default runtime.

## Completed source-level evidence

The fixed reference run used **PyTorch 2.15.0+cpu**, build **d0f2af8b66b20da4baa50644c0cd3f887a2eae2e**, **AVX2**, one thread, `foreach=False`, `capturable=False`, and `differentiable=False`.

The source interpreter executed the authored HIA and the unchanged parent integer-based floating-point functions. Across **26 cases, 124 snapshots and 1931 F32/F64 words**, every compared word matched the actual fixed PyTorch output exactly, including signed zero. Forty-one `grad=None` steps left the complete mathematical buffer unchanged. These finite source-model observations do not establish native compiler or whole-library qualification.

The reference supervisor loaded the interpreter from the original `common.load_pins` result and used the existing process supervisor and exclusive reference lock. Complete before/after custody records were equal: 12636109 bytes, SHA256 `0e033c5195f77e27931f40ab642aaebdc53f109dc1f5d6e2964b83dd1808ba92`. The reference process exited 0 with complete streams and no stderr. No HIA native binary was compiled or executed in this source-level evidence stage.

The matrix covers all 16 combinations of centered, momentum, weight decay and maximize; repeated updates; absent and present zero gradients; default alpha 0.99; alpha 0, 0.5 and 1; a 16-lane vector prefix plus scalar tail; positive momentum and weight decay that underflow to F32 zero; zero learning rate; a present empty gradient; and F64 scalar step state with F32 parameters. Independent controls check epsilon placement, maximize-before-decay, the F64 complement, and scalar-step rounding.

The harness supplies already allocated, zero-initialized, disjoint state buffers. Its presentation of state keys is a caller convention, not evidence of a public optimizer allocator or lifecycle.

## Primary source contract

All source reads are pinned to the actual wheel build above. The inventory commit `31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457` remains a distinct identity.

- [rmsprop.py](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/torch/optim/rmsprop.py): option checks, lazy zero state, absent-gradient skipping and update order.
- [PointwiseOpsKernel.cpp](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/native/cpu/PointwiseOpsKernel.cpp): multiply/add and multiply/divide/add expression ordering.
- [LerpKernel.cpp](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/native/cpu/LerpKernel.cpp) and [Lerp.h](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/native/Lerp.h): centered interpolation and scalar/vector expressions.
- [add.h](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/native/ufunc/add.h): scaled addition and vector FMA.
- [Loops.h](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/native/cpu/Loops.h): two-vector chunks followed by scalar tails.

Complete upstream byte and Git blob identities are in `upstream-pins.json`. Original snapshots and the PyTorch license are retained in `references/`. Source establishes operation ordering; the finite comparison establishes agreement of the explicit FMA profile with this AVX2 wheel on this matrix, not every contraction choice on other builds.

With a present gradient, the scalar step increments once before the tensor loop. Each element then performs:

1. Maximize negation followed by coupled weight decay, using the old parameter. The original gradient buffer is unchanged.
2. Separate `square_avg *= alpha`, followed by the ordered addcmul expression `(1-alpha) * gradient * gradient` with a fused final multiply-add.
3. If centered, `grad_avg = lerp(grad_avg, gradient, 1-alpha)`, then `variance = square_avg - grad_avg * grad_avg`. There is no variance clamp.
4. Square root, then epsilon addition. Epsilon is outside the square root.
5. With positive momentum: `buffer = momentum * buffer + gradient / denominator`, then scaled parameter addition.
6. Without momentum: `parameter += ((-lr) * gradient) / denominator`, preserving multiplication before division.

There is no bias correction or decoupled weight decay. `grad=None` exits before any buffer access. A present empty gradient increments the scalar step. The public caller must also skip initial allocation for absent gradients.

## Integration contract

`interface.json` gives the machine-readable contract. F32 values are IEEE-754 binary32 bit patterns in the low 32 bits of `u64`; F64 option inputs use the complete binary64 word.

| Scalar helper | Result |
| --- | --- |
| `rmsprop_math_alpha_weight` | F32 conversion of the F64 expression `1-alpha` |
| `rmsprop_math_gradient` | Maximize-adjusted gradient plus optional coupled decay |
| `rmsprop_math_square_avg` | Updated second moment |
| `rmsprop_math_grad_avg` | Updated centered first moment, with explicit vector/scalar lane |
| `rmsprop_math_denominator` | Square root of second moment or variance, then epsilon |
| `rmsprop_math_momentum` | Updated momentum buffer |
| `rmsprop_math_parameter` | Updated parameter, preserving the selected expression order |
| `rmsprop_math_step_word` | Unchanged or incremented F32/F64 scalar step |

At unit interpolation weight, the scalar coefficient `-(1-weight)` and vector coefficient `weight-1` have different zero signs. The centered-average helper preserves this distinction; the 17-element reference cases exercise it.

`rmsprop_math_config(s,cfg,lr64,alpha64,eps64,wd64,momentum64,centered,maximize,lerp_width,step_f64)` writes a 96-byte record. The caller must validate original options first. PyTorch checks nonnegative lr, eps, momentum, weight decay and alpha; it does not impose an alpha upper bound of one. The current finite evidence covers the declared cases only.

| Byte offset | Stored u64 |
| --- | --- |
| 0 | F32 learning rate |
| 8 | F32 alpha |
| 16 | F32 conversion of the F64 expression `1-alpha` |
| 24 | F32 epsilon |
| 32 | F32 weight decay |
| 40 | F32 momentum |
| 48 | Centered flag |
| 56 | Maximize flag |
| 64 | Original weight decay is nonzero |
| 72 | Original momentum is positive |
| 80 | Lerp chunk width: 16 for the tested packed AVX2 profile, 0 for scalar |
| 88 | Scalar step uses F64 instead of F32 |

For alpha 0.99, forming the complement after rounding alpha to F32 produces the wrong word. Likewise, testing momentum only after F32 conversion loses positive values such as `1e-50`. The configuration preserves both original-precision decisions.

All buffer addresses are byte offsets inside the supplied HIA `mutbuf`. The raw helpers use buffer primitives and checked index arithmetic. They do not inspect process memory or optimizer object descriptors.

`rmsprop_math_element(s,paddr,gaddr,vaddr,aaddr,baddr,cfg,vector_lane)` updates one admitted F32 element and its allocated state. It accesses optional state only when enabled and does not increment step. A strided integration can resolve logical addresses in its existing descriptor layer and supply the correct lerp lane.

`rmsprop_math_contiguous(s,pbase,gbase,vbase,abase,bbase,step_address,numel,cfg,grad_present)` updates a packed coalesced sequence, increments step once, and returns 0 for absent gradient or 1 for an applied step, including an empty tensor. `rmsprop_math_step_at` is the separately callable scalar-step buffer adapter.

The caller supplies correctly sized disjoint regions for parameter, gradient, square average, optional gradient average and momentum, scalar step and configuration. State is zero at first use. The public layer still owns dtype/shape admission, aliases and strides, lazy allocation, parameter groups, versions, serialization, references and errors. Sparse/complex gradients, non-F32 parameter state, overlapping buffers, foreach, differentiable/capturable modes, and nonfinite parity are outside this qualification.

## Reproduction

```bash
python -B emit.py
python -B compose.py --parent /path/to/3471/aggregate.hepta --output /new/source
python -B check_math.py --parent /path/to/3471/aggregate.hepta \
  --reference /path/to/reference.json \
  --reference-custody /path/to/reference-custody.json \
  --output /new/comparison
```

The emitter only renders source. Composition checks parent/checker identities, new typed calls and CFG edges, function-wide SSA uniqueness, argument bounds, the complete original inverse, and direct dependencies. `source_model.py` is a bounded test interpreter for the retained closure; floating arithmetic executes unchanged HIA functions. The comparator uses exact words, records all differences, and applies no tolerance.

The reference producer/case manifest is fixed at SHA256 `869b4a4f485f62dd0c2fecf0b8a77520b466216c69ea283d28e8e8ff44232976`. The existing reference installation is unchanged. An initial stricter source check caught a duplicate SSA variable name in the store helper; its failed source identity is retained separately, and the correction changed no arithmetic or case.

| Artifact | Bytes | SHA256 |
| --- | ---: | --- |
| Parent 3471 functions | 11316532 | `5df78f18e9d8296457ecd1a226485342dd83ccb4a39f6af26b8ec751cad25c6f` |
| Corrected helpers | 18165 | `b2abcaffba834fd29dd1b0abef9bfa04a9159da8f6424cc756067820b31b4be4` |
| Additive 3487 functions | 11334645 | `46f087409f845320d0179016ebec32aadb1392e483b42c1acf998d32c1fda4fe` |
| Complete fixed reference | 110229 | `0a8feb76f225e47f1a20fd9c1d99319e53d338ccb31f172da44d25ba7cb3f058` |
| Reference custody report | 2842 | `ac990aa4a07d2161f1b63ac886a65adf386f3d603e5eba834bcf190e8c665037` |

Native mathematical fixture evidence, when produced, must remain separate from this source-model stage. It cannot substitute for compilation and qualification of the 3487-function graph or public RMSprop API integration.
