# Native HIA I64 dimension-list reductions: implementation increment

This increment adds opcode 152 to the complete 1,409-function HIA runtime. It implements CPU no-gradient I64 `sum`, `amin`, and `amax` over dimension lists, including negative dimensions, duplicate-axis rejection, scalar inputs, selected empty dimensions, and `keepdim`. Numerical accumulation runs in the HIA-generated native image and produces one fresh output Tensor.

## Results bound to this source and image

- Aggregate source: `5c43e415e0a83df16c35dadba1f205bb2417db9fdd47d5a9db3d1eda44d73642`.
- Cold-linked ELF: `18df12592d3f4cde6070f1bb2e1813fd58ec82fce6027ac5e5e50e3d0362cff7`.
- Complete source admission passed: all 1,409 functions, whole parent inverse, unchanged original 27-unit partition, and twelve refusals of six source variants.
- All 27 object files were compiled afresh; all 28 actual compiler/linker processes exited successfully. Original compiler, linker, stack and object limits were retained.
- The separate fixed-PyTorch reference completed all 135,318 cases: 83,672 successes and 51,646 rejections. Reference success is not native qualification.
- The new qualification driver passed its source/build/reference checks and 62 source/capture/authority negative controls before execution.
- First native execution `1a269337765-10ced-d2dd` ended with exit 1 after the first 54 scalar cases: 24 successes and 30 expected rejections. All 24 outputs had been released. The final new audit demanded zero live rows in all eight ownership tables and observed one Storage row and one type-6 hold row. The exact failed assertion and actual terminal/complete output are retained here. The full 135,318-case native qualification remains open.

The failure is being investigated against saved complete Owner records and the original HIA descriptor-page lifetime. It is not accepted as a successful run; neither the original case population nor the rollback and numerical predicates have been reduced. A separately frozen observer correction and its qualification must be published before any completion claim.

## What this commit contains

The complete production HIA extension and composer, the complete fixed reference observer and frozen case recipes, actual source/cold/reference reports, the source/cold and reference raw process authorities, the independent source review, and the first failed native execution authority are included. The existing parent source remains bound by the composer's exact inverse.

The complete lossless source/cold/reference archive and full captured native records are separate pending deliveries. This increment does not claim that those large records have already been published. Machine-local paths in original reports identify the original records and are retained unchanged.

## Scope

Canonical runtime selection remains unchanged. This increment does not close a full upstream native schema, derivative rule or system acceptance item. Dtype overrides, `out=`, autograd, other devices, full PyTorch API closure, and resource/OOM qualification of this new image remain open. The fixed inventory and actual wheel build commits remain distinct in the reference contract.
