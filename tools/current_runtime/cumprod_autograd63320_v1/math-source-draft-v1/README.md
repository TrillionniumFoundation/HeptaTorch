# Private floating cumprod VJP draft

Parent: complete 3845 source 12613081 bytes, SHA256 096c0d2d0247ab85fbf26cbad40cb2cacf0320acede7d15dc7ea8207b6d188c6.

This is a private mathematical component for new graph kind 63320. It changes no existing function, public command, integer or untracked floating path. The shared scan graph implementation owns node admission, Saved input280/output296, full history checks, accumulation, Version and lifetime.

ABI: cumprodad3845_vjp(s,input,output,seed,grad_output,axis)->u64. All four nodes must already pass the full runtime Tensor validators. The normalized axis is the recorded forward dimension. grad_output must be a separate, initialized, contiguous, offset-zero, untracked kind0 tensor with matching dtype/shape. Only its data is written; inputs/output/seed and all descriptor/Owner/Version state are immutable, apart from the ordinary state error word on an invariant failure.

The emitter preserves the fixed d0f2af8 algorithm, including no-zero reverse cumsum/division, masked zero handling, all first-zero reduction terms (including inf*0), scalar identity, binary64 F32 scan accumulation and the fixed four-level SumKernel order. AVX2 final reduction NaN operand policy still requires the new independent numerical matrix. Higher-order derivatives are outside this first-order component.

Status: draft source has not yet run the original parser/ABI/SSA gates or native numerical tests. No qualification is transferred from untracked cumprod90 or any prior image.
