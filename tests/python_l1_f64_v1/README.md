# Native F64 L1 loss

The final actual-native comparison passes **266/266 + 96/96 + 96/96 + 24/24**
independently frozen cases. The **7 boundary controls** pass separately.
This qualification covers the stated bounded domain.

## Implementation and domain

The binding composes native subtraction, absolute value, multiplication,
sum/mean and division. Tensor arithmetic and gradients execute in HIA.

Input and target must have the same F64 dtype, ranks zero through four, and
at most 256 elements each; their broadcast output is also bounded to 256.
Weights use F64 and exactly the input shape. All operands belong to one
TensorSession. Unsupported extents are refused before intermediate arithmetic.
All three reductions, legacy reduction arguments and the L1Loss module entry
are exercised.

The existing F32 same-parent clone is retained. F64 uses the shared-parent DAG;
cloning that path caused native refusals. The rejected explicit-expand
experiment is absent from the final implementation.

Native broadcast VJP now uses complete shape equality for its direct-copy
decision, preserving sum-to signed-zero behavior for leading singleton axes.
Scalar reductions use the pinned accumulation order and dense physical layout.
Scalar weight gradients multiply each local contribution before summation.

Rebuild the exact final native image from public repository inputs:

~~~sh
python3 -I -S -B tools/current_runtime/f64_scalar_broadcast_vjp_v1/build.py \
  --output /tmp/heptatorch-l1-cold-new
~~~

See [native build and source delta](../../tools/current_runtime/f64_scalar_broadcast_vjp_v1/README.md).

## Fixed qualification

| Cohort | Scope | Final |
| --- | --- | ---: |
| Original cases.py matrix | Layouts, empty/rank-four, broadcast, reductions, weights, module/legacy/error behavior, same-parent/computed DAG, nonfinite values, repeated backwards; includes 12 F32 controls | 266/266 |
| broadcast-rounding-cases.json | 24 lengths from 1 through 256; scalar target; weighted/unweighted sum/mean | 96/96 |
| scalar-shape-cases.json | Scalar shapes (), (1,), (1,1), both sides; transpose, gap, zero stride, empty, signed zero and nonfinite cases | 96/96 |
| scalar-layout-cases.json | Transposed weights/targets at lengths 6, 32 and 64; scalar weight derivatives | 24/24 |
| boundaries.py | Oversize/rank-five and cross-session refusals; unchanged inputs, recovery and owner audits | 7/7 |

Numerical coverage is 482 cases, including the 12 F32 controls. Repeated
experiments and frame totals do not increase that coverage count.

Finite values, infinities and signed zero compare as exact stored words.
Only the frozen NaN-class policy permits NaN payload differences; raw bytes
remain archived. No numerical tolerance was relaxed. Metadata, warnings,
exception type/message, module state and three backward traversals are compared.
Final captures release tensors, audit ownership and close the native process.

## Preserved failed attempts

| Attempt | Original 266 | Rounding 96 | Shape 96 | Layout 24 |
| --- | ---: | ---: | ---: | ---: |
| Initial F64 same-parent clone | 252 | — | — | — |
| F32-only clone guard | 264 | — | — | — |
| Rejected explicit-expand experiment | 264 | — | — | — |
| Supplemental baseline captures | — | 75 | 60 | 12 |
| HIA width-eight attempt | 266 | 82 | 87 | 15 |
| Final HIA width-four and scalar multiplication | 266 | 96 | 96 | 24 |

References and comparison policy remain unchanged. Each capture records its
actual client identity. Earlier observers are preserved in source bundles;
later audit/CPU metadata is not retroactively attributed to earlier runs.

## Oracle and identity

Actual Torch is 2.15.0+cpu, Python 3.12.16, build commit
d0f2af8b66b20da4baa50644c0cd3f887a2eae2e. Pinned source release is
31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457; the relationship is recorded in
compatibility/pytorch-oracle-lock.json.

Observed CPU capability is AVX512, ATEN_CPU_CAPABILITY is unset, and Torch
uses one thread. Effective sum dispatch is **AVX2, four doubles per vector**:
the pinned [sum registration](https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/aten/src/ATen/native/cpu/SumKernel.cpp)
uses the ordinary [dispatch macro](https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/aten/src/ATen/native/DispatchStub.h),
which leaves this kernel's AVX512 entry null. Saved-record simulation matches
all 96 target gradients with width four and only 82 with width eight.
This inference is documented separately from observed hardware capability.

Final native SHA256:
7a8ca50004adc92456114f9ad86c02588dab85afd1c818331166f35436bf156a

Final _functional.py SHA256:
3ff995eac382ebf3a624c680f3cc7aae91179ba5afec7f951df34e22dca3daa3

Final nn.py SHA256:
1cb6afdfa5c7912569ec2b476e149471982f319f1af5485eecc4437ba2ab466f

All twelve final client modules are archived with identities. Concurrent
Mish/SELU and module-state-hook changes are preserved.

## Verification and reproduction

Offline verification requires only the standard library:

~~~sh
python3 -I -B tests/python_l1_f64_v1/verify.py
~~~

It verifies all member hashes, recomputes saved comparisons, and checks complete
request/response envelopes, command order, response extents, frame hashes,
image identities, clean exits and empty trailing streams. Historical failures
must retain their recorded counts. This does not execute Torch or the runtime.

For fresh captures use new output directories:

~~~sh
python3 -I -B tests/python_l1_f64_v1/run.py \
  --backend native --binary "$HEPTATORCH_BINARY" \
  --expected-binary-sha256 7a8ca50004adc92456114f9ad86c02588dab85afd1c818331166f35436bf156a \
  --output /tmp/l1-native-new

"$TORCH_ORACLE_PYTHON" -I -B tests/python_l1_f64_v1/run.py \
  --backend torch --output /tmp/l1-reference-new

python3 -I -B tests/python_l1_f64_v1/run.py \
  --reference /tmp/l1-reference-new/results.json \
  --native-results /tmp/l1-native-new/results.json \
  --output /tmp/l1-comparison-new

python3 -I -B tests/python_l1_f64_v1/boundaries.py \
  --binary "$HEPTATORCH_BINARY" \
  --expected-binary-sha256 7a8ca50004adc92456114f9ad86c02588dab85afd1c818331166f35436bf156a \
  --output /tmp/l1-boundaries-new
~~~

For each supplemental cohort pass its JSON path through --cases-manifest
to both captures and the comparison. The default original matrix has 266 cases.

The evidence receipt inventories the archive, frozen sources, four cohorts,
all intermediate attempts and native traffic. records.tar.xz retains all actual
observations, full wire records, source snapshots and dispatch diagnostics.
Final L1 execution comprises 490 clean native sessions and 56,360 frames:
482 numerical sessions and eight processes for seven boundary controls.
Existing MSE/DAG regressions and native build evidence are maintained separately.
