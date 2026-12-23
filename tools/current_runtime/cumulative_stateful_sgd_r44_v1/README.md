# Cumulative native stateful SGD

This entry adds 17 HIA helpers to the published Complex plain-query / F32 sum candidate: **4,065 functions, 42 units, 20,560 external relocations**, under the unchanged 14 compiler/linker limits. Native image: `7dce23a0ad9dacc5d9d47fea16b60eda1897bea998863a13ec44b99dbe9baa24` (15,376,384 bytes).

The portable entry physically restores and reverses all 60 source/tool files and 14 active client modules, executes 42 native compilations and one link, and reproduces every qualified object and the executable. Momentum, dampening, Nesterov, weight decay and maximization execute in HIA. Python exposes configuration, state dictionaries and the request protocol.

Only the existing `sgd_scalar64_command_v1` function changes and moves from unit 28 to unit 24. The 17 new helpers also live in unit 24. All other 4,047 existing bodies and owners are unchanged. Only active `heptatorch/optim.py` changes.

## Actual same-image qualification

| Population | Scope |
| --- | --- |
| New SGD | direct16, owner16, state12, layout24, IEEE16, coefficient8, protocol63 |
| Original SGD | 82 numerical, derived protocol25, root52, no-grad156, grad-fn64, lowrank48; 4,000 frames and 196 complete owner observations |
| F32 | original221 and ordinary112 |
| F64 | selection234, owner16, protocol16, regression72 |
| SavedTensor / Copy | 204 and 36 |
| Grouped query | 103, including 94 atomic rejection frames |
| Broad regression | 192 and original2,130 plus14 |

All these populations passed on this exact image. They overlap and are not added into a unique coverage count. The original protocol25 case reserving version 2 was explicitly adapted to reserve version 3 after version 2 became implemented; its original failure and whole inverse remain available.

## Actual training and open F64 composition

The training diagnostic uses real forward evaluation, `backward()`, and native stateful SGD. It never assigns fabricated gradients. Eight cases cover F32/F64 momentum, Nesterov, maximization and a two-layer MLP, each with eight steps and a new-session restart from a model/optimizer checkpoint after step four.

All four F32 cases pass. Loss, predictions, gradients, parameters, momentum buffers and version increments match actual PyTorch. Checkpoint restoration reproduces uninterrupted continuation exactly. The actual run records 3,320 numerical comparisons with zero difference, 104 native object audits and 12 complete fresh-process wire replays, including failed F64 sessions.

The complete diagnostic remains **FAIL (4/8)**. Three F64 linear cases are refused with native status 7 during backward before an optimizer update. The F64 MLP is refused in a subsequent Linear forward. All eight actual PyTorch reference cases succeed. Complete reports, tracebacks, workers and fixed case definitions are retained; the diagnostic exits nonzero until these composition failures are implemented and qualified.

Version-2 SGD commits a step atomically; PyTorch error side effects remain an open contract for this image. The separately developed version-3 protocol is not included. Foreach/fused/differentiable execution, the full scalar option domain, high-order AD and accelerators remain open. Default-runtime and full-PyTorch acceptance are unchanged.

## Reproduce

Use a complete checkout containing the published parent namespaces and the exact toolchain pins in `EXPECTED.json`. Preserve the virtual-environment entry path of the actual-PyTorch interpreter.

See `EXECUTION.md` for exact commands and input-index digests:

1. `build.py` restores the public parent, applies the complete delta, and performs a fresh native build.
2. `tests/sgd/run.py` runs the seven new gates and original SGD family on that image.
3. `tests/training/run.py` reproduces all eight real training cases and the four current F64 failures.

Complete source, qualification code, original failures and actual reports are independently indexed. Earlier executables and JSON status labels do not substitute for this image's execution.
