# Upstream source and modifications

The HIA GELU implementation translates the instruction order and the unchanged minimax coefficients from Intel oneDNN. The complete Apache License 2.0 and Intel notices are in [LICENSE.oneDNN](LICENSE.oneDNN).

- Copyright 2019 Intel Corporation.
- Source: [oneDNN jit_uni_eltwise_injector.cpp at b38f97e](https://github.com/uxlfoundation/oneDNN/blob/b38f97eb6f2173513112f15a0481750b8a66e901/src/cpu/x64/injectors/jit_uni_eltwise_injector.cpp).
- Exact Git blob: `249b29d6c22c93db1b1e2257f63c3a461cd4ad29`.
- Modification: a HIA scalar-word translation of the AVX512 GELU erf minimax forward path and the Abramowitz/Stegun backward operation order. The 192 coefficients at the reachable indices 1 through 24 retain their original words. HIA code explicitly represents F32 arithmetic, ordered comparisons, signed zeros and NaN propagation.

PyTorch execution-phase selection was checked against the pinned [Activation.cpp](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/native/cpu/Activation.cpp), [Loops.h](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/native/cpu/Loops.h) and [Gelu.h](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/native/cpu/Gelu.h). The observed CPU path has a 16-word vector width and a two-vector, 32-word prefix followed by the scalar tail. The function `native_gelu_aten_phase` encodes this boundary.

The exact earlier provenance, including the then-pending qualification and failed predecessor, remains in `patch.json`. The later completed 2,944-case qualification is recorded separately in `evidence/qualification-v3.json`.
