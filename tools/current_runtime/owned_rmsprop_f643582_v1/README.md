# CPU F64 RMSprop source extension: 3,582 functions

This package adds a CPU F64 parameter and moment-state path to the existing
public kind-4 RMSprop optimizer. The public create, step, zero-grad, parameter
group, state-read, and normal close operations retain their existing 71–79
protocol. Parameters may be F32 or F64, including mixed groups. An active
moment state has the parameter's dtype. The scalar `step` dtype is selected
independently by the existing ambient F32/F64 scalar setting when the state is
first initialized and remains unchanged after later setting changes.

## Exact source identities and composition

| Source | Functions | Bytes | SHA256 |
| --- | ---: | ---: | --- |
| Qualified parent | 3,542 | 11,479,796 | `e2585890eb2a43c5ad64e7f37384c2dea48f57c90725b1a0c5adedfebc4fce9d` |
| F64 parameter extension | 3,582 | 11,553,514 | `bfaa9c93aa329266fa5e6e13e3816650cbfd610949eb582ad84f99a821d38bf6` |

There are 33 new helpers and seven complete aliases of modified integration
functions. The other 3,535 parent functions are byte-identical. All 16 original
`rmsprop_math_*` F32 helpers remain byte-identical, as do the existing default
scalar getter, setter, lazy step constructor, command route, and header check.
`compose.py` verifies the entire parent byte inverse, every exact derivation,
the full original aliases, HIA signatures, CFG, function-wide SSA, and original
16-argument block limits. The source proof is a structural result; it does not
grant native numerical qualification.

```sh
python -I -S -B tools/current_runtime/owned_rmsprop_f643582_v1/compose.py \
  --parent /absolute/path/to/qualified3542/aggregate.hepta \
  --output /absolute/path/to/fresh3582/source
```

The source does not add any public opcode, optimizer kind, ambient state field,
or global factory behavior. The ambient dtype setting is still consumed only
by RMSprop's lazy scalar step allocation. This is not complete
`torch.set_default_dtype` coverage.

## Fixed source mathematics

The primary reference is
[PyTorch RMSprop at d0f2af8](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/torch/optim/rmsprop.py),
specifically `_single_tensor_rmsprop`. `official-source-index.json` records the
complete bytes, SHA256, original Git blob, and upstream path of all ten primary
source files included here. The fixed wheel is 2.15.0+cpu, build
`d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`. Its separately recorded inventory
commit is `31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457`.

The recurrence follows these operation boundaries:

1. Skip a parameter with `grad=None`, including lazy allocation and its step.
2. Apply `maximize` by negating the gradient, increment the existing scalar
   step, then apply coupled weight decay if its original F64 value is nonzero.
3. Multiply `square_avg` by alpha, then perform `addcmul` with the gradient
   and `1 - alpha`. The complement is computed in F64 and all F64 options keep
   their complete original words.
4. If centered, update `grad_avg` with `lerp`, subtract its square using the
   prescribed `addcmul` operation, and take the square root. Add epsilon after
   the square root in both centered and uncentered paths.
5. If momentum is positive, multiply the existing buffer by momentum, add
   gradient divided by the denominator, then add the buffer scaled by negative
   learning rate to the parameter. Otherwise multiply the gradient by negative
   learning rate, divide by the denominator, and add to the parameter.

The fixed CPU `addcmul`, `addcdiv`, `lerp`, and scalar-add primary sources
establish those expression boundaries. The F64 implementation reuses existing
HIA `add64`, `sub64`, `mul64`, `div64`, `native_elu_fma64`, and
`native_f64_sqrt_word` arithmetic. Its centered Lerp lane selector uses the
fixed AVX2 two-vector prefix width of eight doubles, while the original F32
prefix remains sixteen floats. Numerical agreement with the actual fixed
wheel is a separate gate, including any expression-contraction effects.
The HIA implementation advances the independent scalar step once before its
element loop; all gradient and moment arithmetic within that loop follows the
stated tensor-operation boundaries.

## Integration and preserved behavior

F64 moment allocation uses the existing typed descriptor and rank-aware shape
and stride interfaces. Addressing and data loads/stores use eight-byte words.
The existing F32 branches invoke their complete original functions. The normal
gradient read and zero-grad paths preserve the original binding, detach,
version, and absence checks. All original optimizer version increments are
unchanged. The state audit additionally checks that each active moment's dtype
matches its parameter and that the independent scalar step is F32 or F64.

The source contains both inline rank-0–4 and extended rank-5–64 paths, following
the existing rank-aware optimizer interfaces. The first new public numerical
matrix covers ordinary contiguous rank-0–2 inputs; source availability is not
a claim of numerical qualification for every rank or layout.

## Build and validation boundaries

`build.py` and `resource_build.py` are derived from the complete successful
3,542-function production controllers. The derivation record restores both
original files exactly. All eight frozen builder files, both original tools,
process predicates, two-stream EOF checks, resource thresholds, and limits are
retained: 16 MiB image, 64 objects, 8,192 instructions, 256 functions per unit,
8 MiB stack, and 1,200 seconds per build phase.

The new complete production source has its own actual paired build. The two
fresh images are 13,058,048 bytes, SHA256
`92718bd2fe352a31de7933ee3ac174ce41de2ff6e12ed643255d1ee2b1e5fe01`;
both have 31 units and 100 complete products with matching bytes and modes.
The resource controller observed 39 samples and passed its original gates.
The complete native/reference evidence package is published separately.

The frozen new public plan retains all previous 31 cases unchanged, adds 31
F64-parameter variants and one mixed-parameter dtype-switch trajectory, for
63 cases and 314 cycles. The original 26-case F32 mathematical fixture remains
unchanged and independent. This source package alone does not assert a public
63-case result, qualification of the old image for F64, nonfinite inputs,
GPU, foreach, capturable, differentiable, arbitrary layouts, every Torch API,
or completion of the full PyTorch rewrite.
