# Rank-N mixed-dtype comparisons

This isolated CPU HIA extension implements `eq`, `ne`, `lt`, `le`, `gt` and `ge` for the six existing runtime dtypes, including every ordered mixed-dtype pair and rank-zero Tensor promotion. Every result is a fresh Bool tensor with `requires_grad=False`. Existing differentiable F32 inputs retain their original Storage, Version and graph ownership.

The package adds ten functions to the exact 2527-function parent: nine implementation functions and one retained dispatcher alias. The result has **2537 functions**. The entire parent, including its previous public dispatcher, is recoverable byte for byte. No Torch or host calculation is called by the native implementation.

## Protocol

Each request record has eight 64-bit words:

```text
[60023, 1, action, left_tensor, right_tensor, 0, 0, 0]
```

| Action | Operation | Output dtype |
| --- | --- | --- |
| 1 | `torch.eq` | Bool |
| 2 | `torch.ne` | Bool |
| 3 | `torch.lt` | Bool |
| 4 | `torch.le` | Bool |
| 5 | `torch.gt` | Bool |
| 6 | `torch.ge` | Bool |

Both arguments are Tensor handles; Python scalar overloads are outside this protocol. Inputs use dtype codes `0=F32`, `1=Bool`, `2=I64`, `4=F64`, `5=F16`, `6=BF16` and ranks 0 through 64. Dimensions follow the existing broadcast rules. Options and reserved fields are validated before handles. Retained statuses are 1 for invalid handles, 2 for incompatible broadcast shapes, 3 for allocation failure and 7 for invalid protocol fields.

NaN is unequal to every value, including NaN. Ordered comparisons involving NaN are false. Positive and negative zero compare equal. Bool inputs are compared by their logical nonzero truth values, including noncanonical physical bytes; output bytes are canonical 0 or 1. Integer comparisons retain signed I64 behavior.

Type promotion uses the existing complete rank-zero/category-aware native path. Conversion temporaries use the existing typed-copy kernels with an isolated admission specialization that permits existing differentiable inputs while creating noAD temporary tensors. The prior public 60018 copy contract is unchanged. Same-type inputs remain borrowed; only real conversion temporaries are dropped. Output layout, broadcasting and all loads use the inherited binary path after the actual promoted-input conversion, matching the fixed TensorIterator reference order.

## Source and native identities

| Artifact | SHA256 |
| --- | --- |
| Complete 2527-function parent | `8cc11c0cf49f3f3d11d36eeffad0ae3e901c8a7d0002d60a074038f7d86bfbb1` |
| Complete 2537-function source, 7,883,241 bytes | `a0e88058fc6add7ac038038602f1f4602372fe08f3efab0f330eaa66b6c9712a` |
| Complete native ELF, 9,502,720 bytes | `1c521aca5d469d6589d88cfcfd8f53051f372f3a45ddd562fcdff6d5f7909d42` |
| Fixed stack module compiler | `b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f` |
| Fixed image16 linker | `63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68` |

The independent package build and the cumulative `extensions2537` CLI build each compiled 45 fresh translation units. They produced identical complete source and ELF bytes. Their local execution roots are `/tmp/HeptaTorch-mixed-compare2537-build-v1` and `/tmp/HeptaTorch-extensions2537-cli-build-v1`; their `native/build.json` files retain every native input, object and linker identity. The cumulative build includes all eleven source composition stages.

The composer pins 35 complete inherited function bodies. `derive.py` proves whole-body inverses for seven native specializations. `emit.py` generates the admission and value-selection algorithms. The final inverse restores all 2527 original functions, including the complete previous command body; the other 2526 original function bodies never change.

## Reproduce

Given the exact admitted parent and fixed compiler/linker, build without object reuse:

```sh
python -I -S -B tools/current_runtime/rankn_mixed_compare_v1/build.py \
  --parent /absolute/path/to/parent2527/aggregate.hepta \
  --compiler /absolute/path/to/stack-module-compiler \
  --linker-image16 /absolute/path/to/generator-session-linker-image16 \
  --output /absolute/path/to/fresh-comparison-build
```

Source-only composition is separately available and does not claim native execution:

```sh
python -I -S -B tools/current_runtime/rankn_mixed_compare_v1/compose.py \
  --parent /absolute/path/to/parent2527/aggregate.hepta \
  --output /absolute/path/to/fresh-comparison-source
```

The cumulative launcher is provided by `tools/current_runtime/rankn_extensions_v6`; its earlier stages preserve their complete previous source derivations. Full numerical and ownership validation is in `tests/rankn_mixed_compare_v1` and must be run on the actual complete ELF.

## Qualification scope

The exploratory reference has 1554 actual fixed-Torch calls and is retained separately from the formal population. It demonstrated that interpreting noncanonical Bool bytes as raw integers gives different answers on 42 of 72 dedicated exploratory queries; all 72 actual results match logical truth normalization.

The formal reference contains 1125 ordered cases and 6750 actual calls: 6720 successes and 30 incompatible-broadcast errors. It includes all 65,536 raw Bool byte pairs in each of three layouts, all 36 dtype pairs, rank-zero categories, ranks 0–64, nonfinite values, signed zero, complete F16/BF16 raw-word samples, gapped and strided geometry, broadcasting, empty tensors, retained views and 93 differentiable-input cases.

The fixed oracle is Torch `2.15.0+cpu`, git `d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`, AVX2, one intra-op and one inter-op thread. The collector verifies pinned loaded-library members before and after execution. This is loaded-member custody, not a claim that every file in the oracle installation was independently audited.

**Formal native v2 qualification passed** on the cumulative CLI ELF: all 1125 cases / 6750 comparisons, 3,000,516 compared elements, 2748 successful input conversions, all 93 differentiable-input cases, 30 genuine allocation refusals and 30 smaller recovery calls. All 73 native sessions exited 0 with complete EOF and empty stderr. The first full attempt remains FAIL because its oversized resource fixture was rejected by the factory; its complete raw evidence and original producers are retained. The fresh second run executed the entire unchanged numerical population again. Detailed receipts are in `tests/rankn_mixed_compare_v1/evidence/result-v2.json`. CUDA, additional dtypes, Python bindings, scalar overloads and a complete PyTorch replacement remain outside this package.

## Fixed upstream semantic sources

- [CPU comparison kernels](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/native/cpu/BinaryOpsKernel.cpp): Bool-returning comparison kernels and NaN/zero comparison behavior.
- [TensorIterator](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/TensorIterator.cpp): common-dtype conversion before stride computation, dimension ordering and coalescing.
- [Type properties](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/native/TypeProperties.cpp): rank-zero Tensor type-promotion categories.
