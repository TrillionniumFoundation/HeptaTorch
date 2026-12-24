# Native dense Complex scalar autograd — R46

This independently qualified successor closes the two original Complex AD failures in the fixed 35-case Complex query matrix. It reconstructs the complete 4148-function parent, applies whole-function and whole-method transforms, cold-builds every module, and executes the unchanged controls against that exact image.

## Qualified image

| Property | Frozen value |
| --- | --- |
| Native functions / units / external calls | 4171 / 46 / 21562 |
| Source files / active client modules | 64 / 14 |
| Fresh cold processes / complete products | 47 / 50 |
| Native bytes | 15912960 |
| Native SHA-256 | 56c3dc613022a61962b95db5ce637c34574dc586e483cfe1307336cc0446be9a |
| Existing compiler/linker limits | All 14 unchanged |

Private qualification and a separate actual public reconstruction, cold build and qualification both passed:

| Original control | Result | Preserved requirements |
| --- | ---: | --- |
| Two original Complex AD gaps | 2/2 | Fresh actual Torch observations, exact leaf/retained gradients, complete owner and fresh-process replay |
| Complete Complex query matrix | 35/35 | Every original observation and predicate; unchanged full frozen actual Torch35 reference |
| Complex global sum | 56/56 | Original exact/tolerance comparisons and owner/replay; independently executed f4 baseline retains all 56 failures |
| Actual training/checkpoint restart | 8/8 | Original numerical predicates and 16 fresh native wire replays |
| F64 composition | 52/52 | Original numerical predicates and 52 fresh native wire replays |

The native implementation admits owned dense contiguous Complex64/128 rank-0 through rank-4 tensors, one tracked operand multiplied by an untracked same-dtype rank-0 scalar, full sum, and an explicit same-shape/dtype untracked Complex seed. The graph walk follows a strictly decreasing single tracked parent, bounded by native node IDs. Native VJP conjugates the scalar factor; native accumulation, retained gradients, getter identity and owner lifetimes are included.

The original two AD cases concretely test shape [2], factor 2.0, full sum and an explicit Complex scalar-one seed. They do not establish closure of all admitted inputs, all Complex operators, higher-order AD, or all PyTorch contracts. No Python/Torch numerical fallback is present.

The parent 4148 image's known F64 high-rank 338-case failure remains recorded. The separate numeric fixes to r41_selfmul_saved_check and f64partial_saved_failure_source_r46_v1 are not included, and their passing results are not assigned to this image. Root's later normalization changes are also outside this frozen source.

## Exact parent dependency

Repository: TrillionniumFoundation/HeptaTorch  
Commit: b002b532875320fc345eb5b8f0899dbbeadb6322

Required complete namespaces:

- tools/current_runtime/cumulative_union_4148_r46_v1
- artifacts/current_runtime/cumulative_union_4148_r46_v1

At this package's source freeze, all parent blobs, trees and the commit had been independently read back; the main-ref update was still pending. Exact commit and file pins identify the dependency independently of that ref state.

The public reconstruct.py invokes the exact parent materialize.py and restores **all 12 parent archives**. It checks every encoded/decoded part, joined archive, member name, full file digest and mode. It uses the restored source/native-layer basis, never a previous private candidate. Historical absolute paths remain provenance records; actual execution paths are explicitly rebound into fresh output.

## Full transformation and inverse

The transform directory contains complete before/after bodies for ten existing functions, all 23 new helper bodies, exact changed unit prefixes, two new units, the resulting manifest and the complete Tensor._binary method change. PROJECTION.json fixes runtime append order and per-unit definition order.

| Changed whole function | Existing owner |
| --- | --- |
| complex_tensor_pair_forward_v1 | silu_inplace_f32_forward_v1 |
| gradient_get_public | scan3920v1_28 |
| retained_query | scan3920v1_28 |
| halfclone2806_global_dtype_audit | scan3920v1_11 |
| complex_export_element_v1 | silu_inplace_f32_forward_v1 |
| complex_command_refusal_v1 | scan3920v1_28 |
| backward_command | scan3920v1_21 |
| publicinspect_typed_body_v1 | scan3920v1_27 |
| retained_enable | scan3920v1_28 |
| complex_component_command_v1 | scan3920v1_28 |

New helpers belong only to complex_ad_low_r46_v1 and complex_ad_high_r46_v1. Every existing owner and callable ABI is unchanged. Complete unit checks retain exports/import signatures, definition order, dependency acyclicity, runtime projection and limits. Removed private imports are proved unused by the complete rebuilt unit.

The inverse physically restores **all 62 parent source files and all 14 client modules**, comparing every file in full. All 4148 parent functions are accounted for; only the ten declared bodies differ. Existing complex_sum_all_r46_v1 and finite/SGD numeric helpers remain byte-identical. The only active client change is Tensor._binary; the other 13 modules are exact.

Graph validation independently counts graph edges, Saved/held references and gradient bindings and checks cached totals exactly. It distinguishes public Tensor rows from retired private graph descriptors. A retired descriptor requires typed stale Tensor/Storage/Version identities, zero public/Saved/gradient-binding holds and a positive graph hold; that path never reads freed data. Saved arithmetic factors still pass the existing Saved validator before numeric access. Complex gradient queries precede the older trivial-view shortcut; returned gradients use the generic native publisher.

Public graph names use existing codes 6 and 7 for MulBackward0 and SumBackward0. Codes 20 and 21 are not allocated here.

## Public execution

Use isolated Python, a fresh output location and the exact compiler/linker identities in CONTRACT.json. RUN_CONTRACT.json binds native CPython, Torch Python, five complete Torch package files and the original SGD source file. Keep the full parent dependency in the repository checkout.

~~~sh
REPOSITORY=/absolute/checkout
PACKAGE="$REPOSITORY/tools/current_runtime/complex_dense_scalar_ad_r46_v1"
OUTPUT=/absolute/new-output
INPUTS_SHA256=$(sha256sum "$PACKAGE/INPUTS.json" | cut -d ' ' -f 1)

python3 -I -B -S "$PACKAGE/reconstruct.py" \
  --repository "$REPOSITORY" --output "$OUTPUT/source" \
  --inputs-sha256 "$INPUTS_SHA256"

python3 -I -B -S "$PACKAGE/build.py" \
  --source "$OUTPUT/source/candidate" --client14 "$OUTPUT/source/client14" \
  --compiler /absolute/stack-module-compiler \
  --linker /absolute/stack-linker-session \
  --output "$OUTPUT/cold" --inputs-sha256 "$INPUTS_SHA256"

python3 -I -B -S "$PACKAGE/run.py" \
  --source-directory "$OUTPUT/source" \
  --native "$OUTPUT/cold/native/heptatorch" \
  --python /absolute/native-cpython31216/bin/python3.12 \
  --torch-python /absolute/oracle/bin/python3.12 \
  --torch-package /absolute/oracle/lib/python3.12/site-packages/torch \
  --torch-source /absolute/oracle/lib/python3.12/site-packages/torch/optim/sgd.py \
  --output "$OUTPUT/qualification" --inputs-sha256 "$INPUTS_SHA256"
~~~

Verify the input-index digest against the publication handoff or independently verified commit. SOURCE_INPUTS.json and EXECUTION_INPUTS.json preserve the immutable subsets used by the actual public execution. The final INPUTS.json additionally covers sealed publication records; all shared executable/input bytes remain identical.

build.py verifies every actual compiler/linker request, exit status, stdout/stderr EOF and all 50 complete products. run.py rechecks source, clients, the physical inverse, build receipts and nine physical fields, then executes all five populations. Its summary passes only when all five pass.

The Complex35 controller's reversible envelope change binds the complete successor source/cold identity. The two-case controller's sole portability edit supplies the Torch package location through its request. Worker code, case values, seeds, tolerances, owner predicates, replay requirements and deadlines remain exact. Training/composition change only native/client identities, with complete PLAN/EXPECTED inverses. Complex56 changes only bound source/image/client/environment locations, with a whole request inverse.

## Evidence and retained failures

QUALIFICATION.json and AUTHORITIES.json identify private/public results and actual durable H jobs. ARCHIVES.json lists complete evidence member indices and encoded archive parts. materialize_evidence.py restores both archives into a fresh directory and checks all member names, bytes and modes; supply the verified ARCHIVES.json SHA-256.

Private evidence retains the earlier unqualified draft, v1 module-cycle rejection, v2/v3 compiler failures and full error streams, v4 retain_grad/audit failure and 33/35 matrix, v5/v6 post-backward retained-gradient failures, and the current-parent two-case baseline failure. Failed runtime frames, complete owner observations, replay artifacts, controllers, requests and reports remain original. Old failed v4/v5/v6 images are included.

The selection record identifies reconstructible duplicate source/client trees and cold products omitted from the compressed copy. Their original files remain frozen; complete generators, transforms, source inverse proofs and cold byte identities remain available. No failed report is changed to a passing report.

Public evidence retains the actual source reconstruction receipts, all cold products and 47 process receipts, and complete five-population frame/owner/replay artifacts. It excludes duplicated restored parent archive trees, which remain supplied by the exact parent dependency.

This independent Complex increment does not claim to finish the original 35 broad runtime suites, all operator contracts, or a full PyTorch rewrite.
