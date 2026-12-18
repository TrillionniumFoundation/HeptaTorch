# RMSprop lazy step state: ambient F32/F64 scalar dtype

This source extension adds two normal public controls for an ambient scalar
dtype and makes RMSprop use that setting when it first initializes each
parameter's scalar `step` state. **Only RMSprop consumes this setting.** Other
optimizers and dtype-inferred factories are unchanged, so this extension does
not implement the complete `torch.set_default_dtype` contract.

| Public command | Record words after opcode | Successful response value |
| --- | --- | --- |
| 60080: set ambient scalar dtype | dtype code, then six zero words | 1 |
| 60081: get ambient scalar dtype | seven zero words | current dtype code |

The accepted dtype codes are 0 (F32) and 4 (F64). Both commands return a normal
empty-payload response. The setting initially equals F32, using the existing
whole-state zero initialization. It persists across ordinary commands and
optimizer creation, updates, and release within that runtime session. It is
stored in the newly declared header word at byte offset 4072. The exact 3532
parent contains no uses of literals 4072, 60080, or 60081; its complete normal
initialization and state-header gates are retained, and the new header field
gets its own allowed-dtype check.

For the supported CPU F32 parameter profile, `grad=None` continues to skip
state initialization. When a gradient first appears, the allocator creates a
rank-zero F32 or F64 Tensor through the existing typed descriptor factory.
Subsequent steps choose their arithmetic width from the **actual existing
step Tensor dtype**, so changing the ambient default later does not convert
or reinterpret previously initialized state. All square averages, optional
gradient averages, and momentum buffers remain F32 like their parameters.

The fixed official [RMSprop source](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/torch/optim/rmsprop.py)
uses `_get_scalar_dtype()` for lazy scalar state. The corresponding
[optimizer helper](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/torch/optim/optimizer.py)
selects F64 when the global default is F64, independently of the parameter
dtype. This extension implements that choice for RMSprop's qualified profile.

The complete composed source contains 3542 functions: the 3532 parent, six
new helpers, and four complete aliases for changed parent functions. Only
`command`, `state_header`, `owned_rmsprop_initialize`, and
`owned_rmsprop_apply` change. All 3528 other parent bodies and all 16 original
RMSprop mathematical helpers remain byte-identical. The complete original
3532 source is recovered byte for byte by the executable inverse. The
existing SSA, call-type, CFG, and maximum-block-argument checks remain intact.

Compose with a fresh output directory:

```sh
python3 -I -S -B compose.py --parent /path/to/exact3532.hepta --output /tmp/rmsprop3542-source
```

The source is 11479796 bytes with SHA256
`e2585890eb2a43c5ad64e7f37384c2dea48f57c90725b1a0c5adedfebc4fce9d`.
Its parent is 11464199 bytes with SHA256
`1b6aac54a8684a847a8f016b2459632114e269b09335e8edb0738f6243d07420`.

`derive_build.py` preserves the whole completed 3532 production build and
resource controllers with executable inverses. Only exact source identities,
source population checks, names, and schema labels change. The eight frozen
builder files, compiler/linker pins, original supervision predicates, and all
resource and per-phase limits remain unchanged.

This source checkpoint grants source qualification only. A separate complete
paired native build and exact finite public matrix are required for the new
3542 image. The original mathematical 26-case fixture and the prior public
29-case / 25-compatible-plus-four-extension qualification are preserved
unchanged. F64 parameter updates, sparse, GPU, foreach, capturable,
differentiable, other default dtypes, and complete default-factory behavior
remain outside this extension's declared scope.
