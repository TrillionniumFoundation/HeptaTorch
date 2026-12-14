# Positive-stride overlapping `as_strided` VJP, opcode 208

This additive HIA component materializes the numerical `as_strided` VJP for a
canonical contiguous input and a positive-stride output view, including repeated
storage addresses. It preserves opcode 207 and every inherited non-dispatch
function. It does not attach an autograd graph or close the differentiable
`fill_` history/version blockers.

## Contract

The request is eight little-endian u64 words:

```text
[208, 1, 1, base_handle, view_handle, incoming_gradient_handle, 0, 0]
```

All three tensors must be ordinary noAD tensors of rank 0 through 64, with the
same floating dtype: Float32 (0), Float64 (4), Half (5), or BFloat16 (6). Base and
view must share both the actual Storage and Version. The incoming gradient shape
must equal the view shape; its own strides may be gapped, permuted, overlapping,
or expanded. It may alias another operand.

The base must have exact canonical C strides, including singleton dimensions.
Every non-singleton view dimension must have positive stride. Singleton axes may
have arbitrary valid strides. For a nonempty base and view, every view address
must lie inside the base's visible contiguous interval. Empty derivatives return
the correctly shaped zero output after geometry admission.

The result is an independent ordinary tensor with the base shape, canonical
strides, zero offset, private Storage and Version, and initial version zero.
Malformed requests and unsupported geometry return status 7; incompatible
dtype, shape, Storage, or Version return status 2; invalid or stale handles return
status 1. All admission precedes allocation. The surrounding transaction
restores the complete Owner on failure, including late failures after allocation.

## Arithmetic and ordering

The existing conservative non-overlap predicate chooses the same two paths as
the pinned upstream implementation. Its non-overlap path copies raw incoming
bits through opcode 207's unchanged fill helper. The other path initializes
positive zero, walks the view in logical C order, and accumulates at the
corresponding storage address. Unique-address geometries that fail the
conservative proof intentionally use this arithmetic path too.

Upstream `as_strided_backward` flattens output indices and gradients before
`index_add_` on a one-dimensional backing storage. In the pinned CPU wheel the
scalar kernel performs typed multiplication by one, then typed addition. The
HIA code preserves both conversion steps and the update order; it does not sum
in a wider accumulator and cast only at the end.

Half conversions canonicalize NaN payloads to `sign | 0x7e00`; finite values use
the existing round-to-nearest-even implementation. Half addition selects the
accumulator NaN sign when both operands are NaN. Float32 and Float64 select the
incoming NaN. BFloat16 conversions canonicalize to `0x7fc0`. These decisions
retain two corrections discovered by actual Torch comparisons before the
executor reset described in the test README. The recovered code requires its
own fresh build and full qualification.

Primary upstream implementations, pinned to version 2.15.0:

- [FunctionsManual.cpp](https://github.com/pytorch/pytorch/blob/v2.15.0/torch/csrc/autograd/FunctionsManual.cpp)
- [TensorAdvancedIndexing.cpp](https://github.com/pytorch/pytorch/blob/v2.15.0/aten/src/ATen/native/TensorAdvancedIndexing.cpp)

## Composition and build

`compose.py` accepts the exact 1923-function baseline with SHA-256
`3a508ab004dce02a864f64d5ec6c07dcd215d7a9c9a3c013310de8065bf998b4`,
or an additive successor supplied together with that `--baseline`. It verifies
every inherited non-dispatch function and preservation of the original
dispatcher as a fallback, checks new function and SSA inventories, rejects an
opcode collision, and proves a complete inverse to the parent source. Nine HIA
functions and one saved dispatcher yield 1933 functions on that baseline.

```sh
python3 -I -S -B tools/current_runtime/rankn_as_strided_vjp_overlap_v1/build.py \
  --parent /absolute/runtime1923.hepta \
  --compiler /absolute/stack-module-compiler \
  --linker /absolute/stack-linker-session \
  --output /fresh/overlap208-build
```

The application stays entirely in HIA. Python composes source, orchestrates the
pinned compiler/linker, and runs independent tests. Every application object is
freshly compiled. A build PASS is explicitly not a runtime qualification PASS.

## Open scope

Zero-stride expansion on a varying view axis, noncanonical or overlapping base
geometry, addresses outside the visible base, automatic history construction,
higher derivatives, and differentiable in-place mutation remain outside this
component. Opcode 207 retains its former refusal contract. This component does
not establish full PyTorch parity.
