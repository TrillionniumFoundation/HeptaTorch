# Explicit materialized rank-N `as_strided` VJP

Opcode **207** adds a numerical vector-Jacobian product component written in HIA.
It consumes three existing noAD tensors: the input geometry, an actual
Storage/Version-sharing view geometry, and an incoming gradient. It returns a
new, independent materialized gradient with the input shape. F32, F64, Half and
BF16, including ranks 0 through 64, use the same typed byte-addressing code.

This component does not install an autograd node, connect history, rebase an
in-place view, or attach a leaf gradient. The original differentiable-view fill
cases 36–39 remain HOLD. See [AD_BLOCKERS.md](AD_BLOCKERS.md).

## Command and output contract

The eight little-endian u64 request words are:

```text
[207, 1, 1, base_handle, view_handle, gradient_handle, 0, 0]
```

A successful response returns a fresh Tensor handle, with no payload. The result
has exact canonical C strides, offset zero, a private Storage and Version,
Version zero, one public reference, no base edge and no AD history. Every
operand remains unchanged. The output survives release or mutation of any
operand; mutating the output does not affect them.

The values correspond to this explicitly materialized actual Torch result:

```python
view = base.as_strided(view_shape, view_strides, view_offset)
raw_gradient, = torch.autograd.grad(view, base, grad_outputs=incoming)
result = raw_gradient.contiguous().clone()
```

The native operands themselves are noAD tensors. The separate reference process
constructs the differentiable Torch graph solely to obtain independent expected
results. Raw Torch gradients can be views and have different Version metadata;
the reference records raw and materialized metadata separately.

## Admitted numerical scope

All three operands must be valid existing noAD tensors. The input and view must
share their actual Storage and Version, all three dtypes must match, and the
view and incoming gradient shapes must match exactly.

The input must have **exact canonical C strides**, including singleton axes.
This is stricter than `torch.is_contiguous()`, which permits arbitrary singleton
strides. The output view must satisfy the conservative sorted-stride
non-overlap predicate used by the upstream copy branch. Singleton view axes do
not contribute to this predicate. For nonempty input and view, every view
address must also lie inside the input's visible contiguous interval.

The incoming gradient may have gapped, transposed, overlapping or zero-stride
geometry, and may alias another operand. Its logical elements are read without
modifying any input.

For this admitted branch, the implementation allocates typed output storage,
zeros it, and scatters each incoming raw element into the corresponding visible
input position. No floating-point arithmetic is necessary. This preserves
negative zero, signaling NaNs, NaN payloads, infinities and subnormals in copied
positions. Untouched positions receive positive zero. If either input or view
is empty, the admitted operation returns the zero gradient with the input shape.

Deferred geometries include output overlap, expanded output dimensions,
noncanonical input strides, and nonempty views extending outside the visible
input interval. A mathematically nonoverlapping view may still be deferred:
shape `(3, 2)` with strides `(2, 3)` has unique addresses but enters the upstream
conservative maybe-overlap branch. Supporting that branch requires the actual
typed accumulation behavior, not a weaker alias test.

## Files and validation order

| File | HIA responsibility |
| --- | --- |
| `vjp.hepta` | Canonical input strides, exact incoming shape, conservative output non-overlap |
| `admit.hepta` | Operand states, four floating dtypes, actual alias identities and visible bounds |
| `fill.hepta` | Typed zero initialization and raw-word scatter into independent output |
| `tensor.hepta` | Admission before allocation, typed rank-N result construction |
| `command.hepta` | Strict version/action/reserved words and handle lookup |
| `emit.hepta` | Opcode-specific response |

Unsupported format/scope has status 7. Dtype, shape or Storage/Version
relationship mismatch has status 2. Invalid or stale handles have status 1.
Existing AD operands remain outside this noAD component and follow the inherited
admission refusal. A failed transaction restores the complete Owner, including
allocations, reference counts, data mutations and Version changes made by
earlier commands in that transaction.

## Upstream semantic anchor

The reference is the fixed CPU Torch `2.15.0+cpu` implementation, with
`ATEN_CPU_CAPABILITY=avx2` and one Torch thread. The relevant upstream source is
[`torch/csrc/autograd/FunctionsManual.cpp` at `v2.15.0`](https://github.com/pytorch/pytorch/blob/v2.15.0/torch/csrc/autograd/FunctionsManual.cpp).

- Git blob: `94f18a437f6e0edf57d44872d46c011b2b1b6853`
- Complete source SHA-256: `a8603d6309822a3f93fa4fcb5ada05e2f0f7e29a1b96db64fe6f59ce0c730558`
- Size: 322,787 bytes

The implementation follows the `as_strided_backward` copy branch after excluding
the reduction/index-add and input-overlap branches. The admission restriction
does not claim the whole upstream operation.

## Additive build

`compose.py` admits the frozen 1,907-function source by complete SHA-256:
`d6da1dcf40c35c5999602da0bfdc67e467f000932d00b2de11cecf32d21737dc`.

It also accepts an additive successor plus `--baseline`, requiring all 1,906
non-dispatch baseline functions byte-for-byte unchanged and the old dispatcher
preserved under its fallback name. Opcode 207 must be absent. Eight new HIA
functions and one preserved dispatcher yield 1,916 functions when applied
directly to the baseline. A successor containing opcode 206 can compose first.

`build.py` performs a fresh native partition/compile/link using the pinned HIA
compiler and linker and records complete source/object/executable identities.
It does not reuse earlier objects or invoke Torch. Tests and the strict
reference collector live in
[`tests/rankn_as_strided_vjp_v1`](../../../tests/rankn_as_strided_vjp_v1).

