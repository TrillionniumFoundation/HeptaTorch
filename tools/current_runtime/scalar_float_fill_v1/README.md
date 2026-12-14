# Native tagged scalar conversion and rank-N fill

Opcode 204 accepts original Bool, signed Int64, or IEEE binary64 scalar bits and performs conversion and fill in HIA. Callers do not calculate the destination element on the host. Destinations are Float32 (0), Bool (1), Int64 (2), Float64 (4), Half (5), and BFloat16 (6).

Fill uses the inherited rank-N strided writer, including overlaps, empty tensors, offsets, and rank 64. The existing strict floating leaf supports `no_grad=1`. Differentiable view history, rebasing, and backward execution remain outside this extension. Original Half/BFloat16 differentiable-view fill cases 36–39 remain HOLD; full PyTorch rewrite completion remains false.

## Protocol

```
[204, 1, action, target, source_kind, source_word, option, 0]
```

| Field | Action 1: conversion observation | Action 2: in-place fill |
|---|---|---|
| `target` | Destination dtype | Existing tensor handle |
| `option` | Logical element count for CPU scalar semantics | `no_grad`, exactly 0 or 1 |
| response value | Converted destination element bits | Scalar acknowledgment 1 |
| response payload | Empty | Empty |

Source kind 1 accepts only Bool words 0 and 1. Kind 2 interprets the entire word as signed Int64. Kind 4 interprets it as binary64, including signed zero, infinities, and NaNs. Invalid kinds, unsupported destinations, nonzero reserved fields, invalid versions/actions, and malformed options are refused.

Conversion observation is read-only. Fill reads the actual destination dtype and element count from its descriptor, retains tensor identity and reference counts, and increments the existing shared Version exactly once, including empty fill. Strict leaf checks precede scalar conversion. Conversion validation finishes before storage mutation. A refusal or a later failed command uses the existing whole-request transaction rollback.

## Exact CPU semantics

The fixed reference is CPU PyTorch 2.15.0 with AVX2 selected. F64 to Int64 truncates toward zero after exact signed-range validation: negative 2^63 is valid, positive 2^63 is refused, and infinity/NaN are refused. Bool uses nonzero truth, so signed zeros are false and NaN is true.

PyTorch uses a distinct CPU path for exactly one logical element. Half/BFloat16 singleton fill allows finite overflow to infinity; multi-element and empty fill reject finite values outside the destination range. The empty conversion still runs. The fixed official CPU build canonicalizes Half scalar NaNs to sign-preserving `0x7e00` and BFloat16 scalar NaNs to positive `0x7fc0`; inherited arithmetic conversion helpers have a different NaN-payload policy, so this wrapper normalizes scalar NaNs explicitly.

The scalar's original kind and the exact conversion sequence matter. Int64 to Float32 is direct. Singleton Half/BFloat16 converts Int64 through binary64 before narrowing to Float32 and then the reduced dtype, matching `ScalarOps.cpp`; multi-element reduced-float conversion uses the direct Int64-to-Float32 path. Rounding-boundary inputs distinguish these sequences. Binary64 to Half/BFloat16 narrows through Float32. The native branches are tested against actual Torch bytes.

Fixed-tag upstream sources:

- [CPU fill dispatch](https://github.com/pytorch/pytorch/blob/v2.15.0/aten/src/ATen/native/Fill.cpp)
- [Singleton scalar fill](https://github.com/pytorch/pytorch/blob/v2.15.0/aten/src/ATen/ScalarOps.cpp)
- [CPU fill kernel](https://github.com/pytorch/pytorch/blob/v2.15.0/aten/src/ATen/native/cpu/FillKernel.cpp)
- [Tagged scalar accessors](https://github.com/pytorch/pytorch/blob/v2.15.0/c10/core/Scalar.h)
- [Overflow checks](https://github.com/pytorch/pytorch/blob/v2.15.0/torch/headeronly/util/overflows.h)
- [Half conversion](https://github.com/pytorch/pytorch/blob/v2.15.0/torch/headeronly/util/Half.h)
- [BFloat16 conversion](https://github.com/pytorch/pytorch/blob/v2.15.0/torch/headeronly/util/BFloat16.h)

## Composition and build

The fixed scalar1893 baseline SHA256 is `46e8c8a0ae3169ee181ce7ee6c26c910e11e1f8f91af94076efa47c80b76c360`. `compose.py` accepts this source directly or an additive successor accompanied by `--baseline`. Successor admission requires all 1,892 inherited non-dispatch functions to remain byte-identical and the complete original dispatcher to remain as a fallback. Composition adds five HIA functions and a renamed parent dispatcher. It verifies unique names and SSA definitions, complete function inventories, and a byte-for-byte inverse to the supplied parent.

```
python3 tools/current_runtime/scalar_float_fill_v1/build.py \
  --parent /absolute/path/to/runtime.hepta \
  --compiler /absolute/path/to/stack-module-compiler \
  --linker /absolute/path/to/stack-linker-session \
  --output /absolute/path/to/fresh-build
```

For an additive parent, also supply `--baseline /absolute/path/to/scalar1893/runtime.hepta`. The builder pins partition, RNG, ownership, and native-link dependencies and recompiles every object. Source admission and build success do not imply runtime qualification. See `tests/scalar_float_fill_v1/README.md` for the fixed 8,460-case population, actual-Torch collection, and native execution.
