# Independent default-layout planning model

This model predicts the fixed PyTorch TensorIterator output shape and strides
for two I64 operands. It evaluates layout rules only; it neither performs
arithmetic nor executes native HIA. Native implementation and qualification are
recorded separately in
[the 1383-function candidate](../../tools/current_runtime/rankn_i64_default_binary_v1/README.md)
and [its actual machine-code tests](../rankn_i64_default_binary/README.md).

The fixed primary source is
[`TensorIterator.cpp`](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/TensorIterator.cpp),
Git blob `427a732b852ce00864bbfbf3bc5e3ac2233555fd`, SHA-256
`a71a7ec9ba0532bf1380aa8ebc92975e4acb31414cd4b8eeeba650afe9e4490c`.
The model requires those exact source bytes as an input. Channels-last
contiguity follows the same pinned revision's `c10/core/Contiguity.h`.

## Actual comparison

The separately executed Torch reference contains 2,559 input pairs. All
7,485 successful default-output shape and stride observations match the model;
all 192 incompatible-broadcast requests are rejected. The fixtures exercise
518 C-contiguous paths, eight channels-last paths, 379 equal-stride dense paths
and 1,590 reordered paths. These counts are fixture paths, not operation counts.

The [report](evidence/report.json) binds the exact model, primary source and
reference identities. Every comparison is retained in
[observations.jsonl.gz](evidence/observations.jsonl.gz), with compressed and
uncompressed lengths and SHA-256 values in [archive.json](evidence/archive.json).
No failed case was removed or changed into a contiguous-output comparison.

The model preserves singleton strides in the dense fast path, compares signed
64-bit wrapped byte strides during permutation, and retains real zero products
in reordered empty outputs. It does not claim equivalence for upstream signed
overflow outside the candidate's checked stride domain. Separate original
Torch huge-empty observations and the explicit remaining compatibility gaps
are in [the native test report](../rankn_i64_default_binary/README.md).

## Reproduce

Run with the complete restored 150 reference, the pinned upstream source file,
and a new output directory:

```sh
python3.12 -I -S -B tests/rankn_binary_default_layout/planner.py \
  --reference /absolute/path/to/restored/reference \
  --upstream-source /absolute/path/to/pinned/TensorIterator.cpp \
  --output /absolute/path/to/new-layout-comparison
```

The producer refuses optimized Python because its identity and completeness
checks use assertions. The earlier authoring snapshot used to write the HIA
implementation is preserved byte-for-byte inside the candidate package; this
controller adds an explicit optimized-Python rejection without changing the
layout algorithm.
