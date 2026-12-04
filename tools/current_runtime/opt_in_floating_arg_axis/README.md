# Native floating argmin/argmax: command139 successor

This independent opt-in profile adds single-axis floating argmin/argmax to the exact qualified848 source `7c694aa22f70e7d9ed4f044fce73ad0e56d730b37fd8a38b3c5a3cd4a8165157`. It does not change canonical admission or the stored command132/136 profiles. The new shared-kernel transition is explicit and reversible; all other parent function bodies remain byte-identical, apart from the command dispatcher and entry selector required to add139.

Wire: `[139, tensor, signed_dim, keepdim, mode, 0, 0, 0]`, with mode0=argmin and mode1=argmax. Only this wrapper selects private modes7/8. F32/F64/F16/BF16 are admitted; Bool/I64 remain outside this new command. Results are fresh detached I64 tensors. Existing command132 remains I64-only.

The comparator reads raw IEEE bits. It orders finite values and infinities without converting NaNs, preserves the first NaN and first equal extremum, and treats positive and negative zero as ties. Signed dimensions, scalar dimensions0/-1, keepdim, empty reduced-axis refusal and empty output success follow the shared checked traversal. A new successor qualifier must bind the entire parent-to-candidate projection before crediting native execution.

F32/F64 strided views can be built directly through the existing interface. Half views use the existing F32-view then preserve-format conversion; the actual resulting layout must be reported, including materialization. This profile does not claim new half view construction or non-F32 requires-grad factory support.

At initial source creation this component is **SOURCE_CONSTRUCTED_NATIVE_NOT_RUN**. Native build and qualification evidence is recorded separately after actual execution. The locked Torch oracle probe and parent unknown139 controls are independent observed prerequisites, not native implementation passes.

## First actual execution

The850 native image completed the2400-case locked-Torch matrix and10 real allocation-shortage controls. See validation/floating-arg-axis139-20261204/summary.json and its complete raw archive. The initial source-state statement above describes creation time; these separate receipts establish actual execution. Broader legacy regressions are not credited until their own reports complete.

## Legacy regression closure

The same 850-function image also passed 8,708 legacy matrix cases, 15 additional actual OOM controls, and 18 unknown-command differential cases against its 848-function parent. See validation/floating-arg-axis139-regressions-20261204. Across both evidence commits the scope contains 11,108 matrix cases and 25 real OOM controls. The two outer-runner argparse failures are preserved; the corrected invocations run the original qualifiers unchanged.
