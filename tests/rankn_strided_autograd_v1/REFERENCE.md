# Actual F32 direct-leaf strided autograd reference

The fixed population has **2,088 cases and 8,352 actual backward calls** on
CPU PyTorch `2.15.0+cpu`, source commit
`d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`. The complete local collector,
independent raw reader and private-environment checks have passed.
The [original execution record](../../reports/rankn_strided_autograd_v1/reference-local.json)
retains all four process results and their complete streams.

| Population | Cases | Input scope |
| --- | ---: | --- |
| Every rank from 5 through 64 | 1,800 | Ten view geometries and three complete finite F32 physical patterns |
| Different leaf and view ranks | 144 | Six leaf ranks, six view ranks and four geometries |
| Reduction stress | 144 | Zero strides, positive overlap, expanded axes, cancellation, subnormal and signed-zero words |

The population SHA-256 is
`0c677bff7183c9de05798dc3b2fbeef11ecd5abb1ed9acdcfc7050bebbf4a53a`.
`cases.py` creates only raw inputs and geometry. It computes no forward values
or derivatives. Each leaf is a continuous F32 tensor with storage offset 2 and
explicit padding in its complete backing allocation. Its detached Tensor is
the actual gradient leaf. The view is made by calling that leaf's `as_strided`
method with the exact original shape, strides and absolute storage offset.

Every successful construction is followed by four actual `backward` calls,
using four independent explicit seeds and `retain_graph=(True, True, False,
False)`. Immediately after the second call, the collector executes
`leaf.grad = None`. It preserves the complete state before and after every
backward and clear. Empty views, offsets beyond an empty tensor's backing
allocation, overlapping views and views extending outside the leaf's logical
span remain in the population.

## Actual observations

All 2,088 constructions and all 8,352 backward calls succeeded in this fixed
environment. In particular, the fourth call succeeds after the third call
uses `retain_graph=False`. All 2,088 gradient-clear events succeeded.
No success was required in advance: the collector records literal exceptions,
warnings and after-state for an error and continues every remaining applicable
attempt.

The observed leaf-gradient Version sequence is `1, 2, 1, 2` in all cases.
For the 180 views extending outside the leaf's logical span, the returned
leaf gradient has storage offset 2 and a larger physical allocation than its
logical payload. The other 1,908 cases have offset 0 and a physical allocation
equal to the logical byte length. These are recorded runtime observations
for the native implementation to match.

## Complete state and source custody

Each row contains `initial`, all four `seeds_before`, `outcome` and `final`.
The successful outcome contains `after_construct` and all four `backward`
records. Each backward contains `before`, its literal outcome and `after`;
the second also contains the separate `clear_gradient` outcome and after-state.

Every state retains complete physical and logical bytes, shape, stride,
storage offset, TensorImpl and StorageImpl identities, data pointers, Version,
autograd flags, base identity, gradients and external input buffers. Reading
the nonleaf gradient does not retain it. Any resulting observer warning is
captured separately from the actual operation's warnings. The observer holds
no extra gradient Tensor reference across a backward call.

`reference.py` and `reference_rows.py` retain whole-file inverses to the pinned
original collector and reader. Their complete wheel, installed-member,
process-map, isolated-interpreter and unchanged-source checks remain in force.
The pure reader decodes every stored snapshot, reconstructs each logical byte
projection from its whole physical allocation, verifies every state transition
and recounts every literal success and error. It executes neither Torch nor
the HIA runtime.

The separate environment checks before and after collection compare all
12,567 immutable official wheel members, 751,277,549 member bytes and all
17,643 files in the independent CPython installation. The actual reference
uses one CPU thread, one interop thread and AVX2 dispatch. The full official
wheel SHA-256 is
`0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3`.

## Reproduce

Use the complete pinned private reference installation and its original copy
manifest. Save each phase in a new evidence directory.

```bash
"$reference_prefix/bin/python3.12" -I -B \
  tests/rankn_strided_autograd_v1/reference.py \
  --wheel "$reference_prefix/pytorch-reference-wheel.whl" \
  --lock "$reference_prefix/strict-oracle.lock" \
  --output /absolute/fresh-strided-reference

python3 -I -S -B tests/rankn_strided_autograd_v1/reference_rows.py \
  --reference /absolute/fresh-strided-reference \
  --output /absolute/fresh-strided-reference-readback.json
```

Run the unchanged `tests/rankn_float_copysign_v1/reference_environment.py`
with `--prefix`, `--wheel`, `--copied-manifest` and distinct `--output` paths
before and after these commands. The saved local producer records the exact
complete execution used for this result. A first local preparation attempt
stopped before either Torch or native execution because the partial checkout
lacked the original process helper; the missing pinned original files were
restored before the separate successful attempt.

This reference qualifies the stated actual Torch observations. Native HIA
strided-autograd execution, broader dtype and chained-view support, and
whole-PyTorch acceptance have separate execution requirements.
