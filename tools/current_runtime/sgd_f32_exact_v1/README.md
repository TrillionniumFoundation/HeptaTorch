# Native SGD arithmetic and large F64 leaf-view validation

This optional source capsule extends the complete `sgd_f64_scalar64_v1`
runtime. It repairs F32 SGD's multiply-add rounding and NaN handling, and
admits fully validated F64 leaf views above the backward graph's 256-element
budget to streaming SGD and object audit. It changes neither the default
runtime selection nor any backward graph limit.

The cold-built native image is:

```text
e854c00c855ce6136ebbd031c7e3119e864d55b76b3839b12978eea4272008a0
```

Its complete source contains 3,861 functions in 31 compilation units. Two
fresh native builds produced identical binaries and all 31 identical object
products. Both used the original compiler, linker, stack policy and all 14
resource limits. The actual ELF relocation census is 32,520 external calls,
leaving 248 below the unchanged 32,768 limit. `expected-products.json` freezes
the source, manifest, toolchain, objects and linked image; `build.py` checks
every one of those products on replay.

## Source changes

| Function | Exact change | Preserved behavior |
| --- | --- | --- |
| `f64sgd2971_previous_sgd` | Replace `mulf(lr, gradient)` followed by `subf(parameter, product)` with `negf(lr)` and `tsgd_ieee_fma32(gradient, negative_lr, parameter)` | Command 9 decoding, rate and tensor guards, traversal, gradient binding, storage writes and version increments |
| `f64sgd_scalar64_step_v1` | Use `sgd_f64_node_valid_v1` for its initial node-admission call | Binary64 scalar protocol, leaf/retained-gradient guards, nonoverlap checks, gradient reads, writes and versions |
| `f64ad_audit_node` | Use the same full leaf-state fallback for its initial admission call | Subsequent ownership counts, retained-root relations, private handles and scratch-state checks |
| `f64_dtype_audit` | In `legacy_leaf_view`, call `f64leafview_valid_v1` instead of the bounded AD-view validator | Dtype, geometry, gradient-binding, base-lifetime, version and view-flag validation |
| `sgd_f64_node_valid_v1` | New helper: retain the existing AD-node validator, then try the existing full leaf-view validator | Every existing accepted AD node and every AD budget |

The source derivation checks each replacement against its exact predecessor
body. The other 3,856 predecessor functions remain byte-identical.
`ranknmmad3128_audit_private` moves, without changing its body, from unit 16
to its sole caller's unit 20. This makes room for the new helper while
preserving the 256-function unit ceiling and an acyclic import graph.

The dtype-audit substitution also preserves the required gradient flag. That
branch is reached only if the view flags exceed one or differ from the view
field. The full validator requires `view = 1`, `requires_grad` in `{0, 1}`,
and `flags = (requires_grad << 1) | 1`. A valid untracked leaf has both fields
equal to one and cannot reach this branch. The bounded
`f64leafviewad_requires_v1` function and its separate inplace-AD caller remain
unchanged.

## Why the arithmetic change is necessary

The fixed Torch 2.15 CPU reference implements plain eager SGD by applying
`parameter.add_(gradient, alpha=-lr)`. Its AVX2 add kernel uses a fused
multiply-add, and the installed wheel's scalar path has the same one-rounding
behavior. The old HIA command separately rounded multiplication and
subtraction. It differed by one ULP on ordinary values, and its generic
arithmetic discarded NaN signs and payloads.

The existing HIA `tsgd_ieee_fma32` helper supplies the required operation.
No numerical arithmetic is delegated to Python or to Torch at runtime.
`source-review.json` records the exact upstream implementation paths and
Git blob identities, the actual oracle build commit, and the audit-guard
argument.

The public `maximize=True` frontend negates a detached native gradient,
temporarily binds that result, executes SGD, restores the original binding,
and drops both temporary tensors in a single native transaction. Negation is
performed before the update, preserving signed zeros and NaN behavior. The
original gradient object and its graph remain available afterward.

## Validation scope

The initial arithmetic profile passed 266 of 266 independent Torch 2.15
exact-byte cases, 20 native rejection/strided-lifetime/concurrency controls,
and all 25 original optimizer cases with three explicitly documented
successor mappings. Their traces contain 28,717, 976 and 760 frames,
respectively. The matrix includes both directions, F32/F64, ranks 0–4,
empty tensors, offset and transposed views, large strided views, random
finite bit patterns, infinities, signed zeros, and NaN signs/payloads.

This capsule inherits the predecessor's mixed gradient-getter ownership
rules. Some legacy getter paths acquire a public reference while another
path reuses a reference. Object audit alone does not prove that a client has
balanced every acquired reference. The stricter optimizer lifecycle suite
therefore requires the later merged runtime with a uniform owned getter and
the `owned_gradient_results` capability bit. Its success/failure cleanup and
callback checks are separate from this arithmetic qualification; see
`tests/python_sgd_maximize_v1/lifecycle.py` and that suite's evidence.

These finite matrices do not qualify the full optimizer contract or a full
PyTorch rewrite. Momentum, dampening, weight decay, Nesterov,
`differentiable=True`, `foreach=True`, and `fused=True` remain guarded in the
public plain-SGD object.

## Reproduce the cold build

First reproduce the qualified `sgd_f64_scalar64_v1` parent using its own
instructions. Then run:

```bash
python3 -I -S -B tools/current_runtime/sgd_f32_exact_v1/build.py \
  --parent-build /absolute/path/to/qualified-scalar64-build \
  --toolchain /absolute/path/to/original-qualified-toolchain \
  --output /absolute/path/to/new-sgd-f32-build
```

The output directory must not exist. The parent must have the frozen
`828fbac5…` native identity and its complete source basis. All 31 modules are
compiled afresh; no predecessor object is reused. The produced executable
is `cold/heptatorch`. Run the public numerical suite with an independent
fixed reference and an explicitly frozen binding directory, as described
in `tests/python_sgd_maximize_v1/README.md`.
