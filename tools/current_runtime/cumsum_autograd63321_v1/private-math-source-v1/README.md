# Private floating cumsum VJP

Fixed parent: complete3845 source12613081 / 096c0d2d0247ab85fbf26cbad40cb2cacf0320acede7d15dc7ea8207b6d188c6. This component adds cumsumad3845_lane and cumsumad3845_vjp and retains every original parent and16 cumprod mathematical function byte.

The fixed PyTorch d0f2af8 FunctionsManual.cpp returns the seed for numel<=1 or an axis of extent1. Other inputs use reverse cumsum. The new lane reads the seed in reverse logical order, keeps the F32 accumulation in binary64, narrows each stored prefix, and preserves dtype-specific floating addition order. It uses the exact cumprod VJP outer shape/dtype/axis/dense-output/independent-Storage checks; the complete two-anchor inverse is included.

ABI: cumsumad3845_vjp(s,input,output,seed,grad_output,axis)->u64. The caller must fully validate all four Tensor descriptors and supply a new, initialized, independent contiguous kind0 grad_output. Only contribution data and the ordinary error word may be written. The graph implementation owns reference lifetime, incoming gradients, retained gradients, and accumulation. This mathematical derivative requires no saved input values. Public graph admission and backward dispatch are separate pending integration work.

Run isolated Python3.12 -I -S -B derive.py --parent-source <complete3845> --cumprod-math <complete16-function-source> --output <new-directory>. This source-only emitter checks the full closed input population, all3845 original function bodies, all18 mathematical functions and the original16-block-parameter limit. Native parser/compiler and numerical qualification are not implied by source generation.
