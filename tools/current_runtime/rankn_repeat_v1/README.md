# Native rank-N repeat and tile

Opcode 226 implements CPU strided `Tensor.repeat` and `torch.tile` in HIA.
The kernels compute output geometry, traverse actual input strides, copy raw
typed storage words and allocate independently owned output tensors. Inputs
may be scalar, empty, noncontiguous, overlapping or zero-strided. Dtype IDs
are F32=0, Bool=1, I64=2, F64=4, F16=5 and BF16=6.

`repeat` requires at least as many factors as input dimensions. `tile` prepends
factors of one when its list is shorter. Both prepend source dimensions of one
when the factor list is longer. Factors paired with a nonzero source dimension
must be nonnegative. Zero source dimensions remain zero even for negative
factors, following target-size multiplication in the
[fixed upstream source](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/native/TensorShape.cpp).
The actual Torch collector separately verifies this source interpretation.

Every output owns fresh Storage and Version objects, including all-ones factors.
Offset is zero and layout is contiguous. Output rank is at most 64, every
dimension is at most 262,144, and element count is at most 16,777,216. Dense
strides must fit signed 64-bit integers. Empty outputs skip source-data reads.
AD inputs receive explicit status 7 before descriptor validation, including
extended-rank typed AD tensors. This extension adds no backward formula.

## Protocol

The inherited eight-word HTORCH03 record is
`[226, 1, action, source, payload, factor_count, 0, 0]`.
Action 1 is repeat and action 2 is tile. The source may be an earlier same-frame
result. The complete signed-64 factor list must be 8-byte aligned, after the
command table and inside the request; its length is 0 through 64.

Success returns a fresh Tensor handle and empty payload; opcode 147 queries,
reads and releases it. Malformed records return status 7, invalid dimensions 2,
invalid handles 1 and allocation failures 3. Failure rolls back the entire
Owner, including the effects of a successful prefix in the same transaction.

## Native build

The composer accepts complete HIA2019 or an additive successor with its native
dependencies. It changes only `command`, retains the entire previous dispatcher,
and proves a byte-for-byte inverse to its parent. Seven helpers and the retained
dispatcher add eight functions. No parent execution qualification transfers.

```sh
python3 -I -S -B tools/current_runtime/rankn_repeat_v1/build.py \
  --parent /absolute/path/to/parent/aggregate.hepta \
  --compiler /absolute/path/to/stack-module-compiler \
  --linker /absolute/path/to/generator-session-linker32 \
  --output /new/repeat226
```

All application objects are freshly compiled with pinned native tools. Full
source, input identities, process streams and ELF identities are recorded.
Python build and test drivers supply no runtime tensor computation.

## Validation

The tests in `tests/rankn_repeat_v1` collect actual locked Torch observations,
then run the HIA ELF separately. They compare all geometry and raw data,
independent Storage/Version identities, input immutability, retained views,
mutation/release survival, final reclamation and whole-Owner rollback.
Real allocation failures run under a measured 20-MiB child limit, followed by
successful smaller operations in the same native process.

`reference.py --model-only` explicitly records that Torch was not executed.
Its native result is `PASS_NATIVE_REPEAT_ANALYTIC_CASES`, not actual Torch
differential qualification. The layout Actions workflow verifies the complete
official wheel and compares both new layout families on the same native ELF.

General AD, accelerators, the complete original regression and full PyTorch
contracts remain separate gates. Whole-PyTorch closure counters are unchanged.
