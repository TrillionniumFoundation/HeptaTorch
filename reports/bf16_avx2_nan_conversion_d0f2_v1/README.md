# BF16 AVX2 conversion at fixed PyTorch commit

Read-only review of PyTorch `d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`. The seven complete upstream files are retained under `upstream/`, with full SHA-256 and Git identities in `review.json`.

## Source result

AVX2 `cvtfp32_bf16` converts every NaN lane to **0xffff**. Ordinary CPU scalar `BFloat16(float)` converts NaN to **0x7fc0**. Both discard NaN sign and payload. For AVX2, the ordered self-comparison selects the literal 0x0000ffff before unsigned packing; for the scalar constructor, the isnan branch returns 0x7fc0. Non-NaN conversion uses the same unsigned round-to-nearest-even formula.

The BF16 vector **fmadd** specialization converts all three inputs to FP32, calls `_mm256_fmadd_ps`, then directly calls the two-register `cvtfp32_bf16`. This proves its final NaN encoding, as well as the separately retained vector operator+ path. Scalar addition and `c10::convert<BFloat16,float>` return through the ordinary scalar constructor.

## Corrected direction of the reported failure

native_frontier checked that the fixture reports `(want, actual)`: the actual failure was **Torch expected 0x7fc0, HIA actual 0xffff**. An earlier message reversed the labels. The original failure bytes and assertions are not changed. This source review does not re-execute the case or infer dispatch from its size.

A global scalar-rounding change to 0xffff would alter an upstream scalar rule. Production changes must preserve the proven operation, layout, vector extent, and scalar-tail conditions. build_integration owns that TensorIterator route analysis; this record covers conversion definitions and their direct call chains only.

## Scope

No HIA source or fixture was changed. No native or Torch process was started. Source-level conversion evidence does not grant numerical qualification, and this record makes no claim about AVX512 or device conversion behavior.

## Primary source locations

- [AVX2 conversion overloads](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/cpu/vec/vec256/vec256_16bit_float.h#L50-L99)
- [BF16 vector fmadd](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/cpu/vec/vec256/vec256_bfloat16.h#L250-L264)
- [Scalar NaN rule and CPU constructor](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/torch/headeronly/util/BFloat16.h#L100-L138)
- [Scalar addition](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/torch/headeronly/util/BFloat16.h#L186-L189)
- [Scalar convert dispatch](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/torch/headeronly/util/TypeCast.h#L325-L329)
