# F64 training through the common native DAG

Ten complete HIA functions repair F64 linear and multilayer training on the published stateful SGD candidate. The executable contains **4,065 functions in 42 units with 20,555 external relocations**. All 14 compiler/linker limits remain unchanged. Native image: `29bee1d285db550270ab4f4d696f182e47f3daf74f7be7504a917933666e7e05` (15,372,288 bytes).

Matmul previously processed a transpose/view adjoint inside its own backward helper while the common scheduler still queued that view. The second visit encountered an empty gradient slot. Matmul now routes each contribution to its actual parent in the common DAG. ReLU joins that scheduler with its existing strict node schema, output SavedTensor version validation and native VJP. Matmul accepts validated preceding DAG operations, with local node checks separated from complete graph traversal.

The other 4,055 HIA bodies, all function ABIs, owners, imports, exports, positions and all 14 active Python modules are unchanged. Numerical computation and differentiation remain native HIA. The public entry restores and reverses all 60 source/tool files and 14 client modules, runs 42 native compilations plus one link, and checks every object and the complete executable.

## Actual qualification

| Fixed population | Actual result |
| --- | --- |
| F32/F64 momentum, Nesterov, maximize and two-layer MLP | 8/8 actual forward/backward/SGD training cases |
| Checkpoint restart | Eight steps per case, fresh-session restoration after step four, four continuation steps exactly match uninterrupted execution |
| Training numerical comparisons | 6,640 fields, maximum absolute difference 0 |
| Native training audits and replay | 208 owner audits; 16 fresh-process complete wire replays |
| F64 factory, Parameter and Linear compositions, with sum/MSE, bias, explicit seeds, input gradients and ReLU | 52/52; 996 numerical fields, maximum absolute difference 0 |

The workers never assign fabricated gradients. The original 4/8 training failure and the intermediate 7/8 result remain in the evidence directory. Population counts overlap and are not summed into a unique coverage count.

## Remaining contracts

The additional 16-case graph diagnostic preserves six open parity cases. Five cannot execute their mutation because the public Tensor interface lacks `add_`. Repeating backward on a released ReLU graph with a retained gradient raises on both implementations, but PyTorch updates the retained gradient before raising while the current atomic native frame rolls back that update. Ten cases currently match the complete actual reference outcome. The diagnostic exits nonzero until all cases match.

This entry keeps the parent's version-2 SGD semantics and bounded CPU feature profile. The separately developed version-3 optimizer protocol and Complex leaf extensions have their own cumulative qualification. Full PyTorch API, accelerator, higher-order differentiation, error-side-effect and original complete/default-runtime acceptance remain separate requirements. No full rewrite completion or default promotion is claimed here.

See **EXECUTION.md** for exact commands and fixed input-index digests. The training and composition entry points require every declared case to pass; the graph diagnostic retains the current failures.
