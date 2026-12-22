# Native log-softmax backward across every supported axis

This source capsule repairs two CPU float32 log-softmax backward differences
against the repository-pinned PyTorch 2.15 AVX2 reference. It composes on the
complete [binary64 SGD runtime](../sgd_f64_scalar64_v1/README.md).

For every non-last axis, exponentiation now follows the actual contiguous
inner dimension: groups inside a complete eight-lane block use the existing
native vector exponential, while the tail uses the existing scalar path.
The last-axis path retains its original exponential. The final backward
expression uses the existing native fused negative multiply-add helper on
every axis. The previous implementation enabled these paths only for a
subset of spatial layouts, producing one-ULP gradient differences on a
transposed matrix and on rank-three and rank-four tensors.

The reference operation order comes from the pinned upstream
[SoftMaxKernel.cpp](https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/aten/src/ATen/native/cpu/SoftMaxKernel.cpp).
The executed oracle is the separately pinned wheel build
`d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`, as recorded in
`compatibility/pytorch-oracle-lock.json`.

## Reproduce

```sh
python3 -I -S -B tools/current_runtime/softmax_axis_backward_v1/build.py \
  --parent-build /absolute/completed/sgd-scalar64-build \
  --output /absolute/new/softmax-axis-build
```

Without `--parent-build`, the command reconstructs the complete parent from
the original scientific packet. `--archive` and `--packet` accept the same
fixed input at a different location. Each output directory must be new.
The parent build record identifies the native compiler and linker, whose
bytes are revalidated before use. Every unit is freshly compiled and the
complete executable is freshly linked.

## Complete source and build checks

Only `classndlog3613_backward_exp` and `classndlog3613_backward_value` change.
Their signatures remain identical. All other 3,858 complete function bodies
are preserved. The affected unit is `scan3920v1_15`; its imports are rebuilt
from the complete function bodies. No forward operation or wire command
changes.

| Product | Verified value |
| --- | --- |
| Complete functions / compilation units | 3,860 / 31 |
| Runtime source SHA-256 | `e9f8c3df968b967754225a271b17ff7bd3d826b062b07c0bef355ed8f4e0608b` |
| Complete image SHA-256 | `54177069285589c1b5fa4074caebb5434f8056092fb2f4975325c3af8f4c968c` |
| Actual external ELF relocations | 32,519 |
| Remaining external-call positions | 249 |
| Original resource limits | All fourteen unchanged |

Two complete cold builds produced identical images and all 31 identical
objects. The reproducible public entry checks each fresh object, the whole
image, source and manifest, toolchain identities, stack usage, and actual
ELF relocation count against `expected-products.json`.

The public softmax comparison retains its original 204 cases and adds 80
method/top-level cases across every dimension, including vector blocks and
scalar tails. Against this isolated image, **272/284** strict cases and all
**59** interface controls pass. All remaining twelve failures are the
separately identified initial-gradient Version mismatch for `narrow` and
tracked `expand`, both of which the old frontend maps to `as_strided`.
They are retained as failures; their fixes belong to distinct native view
semantics. Every original arithmetic mismatch is repaired. Numeric checks
require exact finite, infinite, and signed-zero words; NaNs use class
equality. These results do not qualify all PyTorch schemas or promote the
default runtime.

The companion public frontend and its complete differential runner are in
`tests/python_softmax_v1`. Complete source/build receipts are under
`validation/`; the same-image runner keeps the initial failures and each
candidate's full native request/response streams.
