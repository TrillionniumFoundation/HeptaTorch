# Native normalization module publication

This independent package exposes nn.Softmax, nn.LogSoftmax, nn.Softmin and nn.Softmax2d through the native F32 runtime. Source reconstruction, a fresh 45-process cold build and the complete fixed 494-case native public entry have actually run. The public comparison is byte-identical to the frozen final comparison: **494/494**.

The image is **72f205d80593458ed05f57cd5abf579a832c058c3e8b08255138fd8e4256f5f6**, 15,798,272 bytes. Its source has **4,148 functions, 44 units and 21,196 external calls**, in 62 files plus a separate 14-module active client. All 14 compiler limits are unchanged. Native numerical execution remains in HIA; Python supplies the API and wire transport. The native worker executes with -I -B -S and verifies that Torch and NumPy were not imported.

## Published parent and exact transforms

Use the complete tools/current_runtime/cumulative_union_4148_r46_v1 and artifacts/current_runtime/cumulative_union_4148_r46_v1 namespaces from **TrillionniumFoundation/HeptaTorch commit 69a02b2bd445fe7c17d222e1ae22d384de5ba068**: 317 files, 84,910,104 bytes. Reconstruction verifies the exact parent entries and all twelve archive descriptors, encoded/compressed bytes, member bytes and modes.

PARENT_PUBLICATION.json records the published commit, scope trees and complete local content check. CONTRACT.json was frozen before the parent ref advanced. Its older b002b532875320fc345eb5b8f0899dbbeadb6322 value is historical content provenance, not a published-main assertion. The current published parent contains identical complete content. Executable inputs and frozen source/execution indices are unchanged.

| Stage | Complete existing function replacements | External calls |
| --- | --- | ---: |
| Numeric | f64partial_saved_failure_source_r46_v1; r41_selfmul_saved_check | 21,190 → 21,193 |
| Query | publicinspect_typed_body_v1 | 21,193 |
| Normalization | classndlog3613_backward_exp; classndlog3613_eligible; classndlog3613_forward; classndlog3613_lane; native_softmax_exact_group | 21,193 → 21,196 |

The eight changes add no functions or units. Reconstruction checks complete bodies, owners, ABIs, module prefixes/imports/exports and manifests. Each stage materializes the complete 62-source/14-client inverse; the composed source inverse restores the original parent. The other 4,140 bodies and all existing owners, ABIs and limits remain exact.

Three client files change: four whole normalization functions in _functional.py; an exact appendix after the entire original nn.py prefix; and two explicit insertions into _tensor.py. Public query codes **20 and 21** name SoftmaxBackward0 and LogSoftmaxBackward0. The other eleven active modules remain exact. The complete 14-file inverse is materialized and checked. Embedded legacy source clients and the separate active client are identified separately.

## Original 494 population and results

The unchanged population has 466 forward and 28 configuration cases: Softmax, LogSoftmax and Softmin each have 160, and Softmax2d has 14. It covers ranks 0–4; plain, tracked and no_grad modes; contiguous, offset, transposed, permuted, gapped, overlapping, zero-stride and channels-last layouts; empty tensors/axes; IEEE special values; invalid dimensions/ranks; configuration, module behavior and hooks. Tracked paths retain and then release the graph, record leaf/view gradients and verify unchanged inputs.

The original comparator requires exact finite, infinity and signed-zero words. Its original NaN rule accepts two IEEE binary32 NaNs while preserving both words. Metadata, module observations and errors are exact. Warning categories/messages are exact; full source positions remain recorded. Cases, numerical predicates, owner checks, replay and timeouts are unchanged.

Every one of the 466 native sessions retains the original eight-table/84-field owner checks and fresh-child replay. Public execution retained **63,813 wire frames and 1,711 owner replay reads**. Only PLAN.owner_path is relocated to the byte-identical public helper. The original plan and a complete byte inverse prove that cases, comparison policy and every other field remain unchanged.

The public entry executes all native cases and the original comparator anew against the frozen, complete actual Torch 494-case report. It does not claim a fresh 494-case Torch run. A fresh subprocess verifies the bound Torch build/git identity, CPU capability and thread count. RUN_CONTRACT.json binds native Python, Torch Python, five full Torch package files and two original normalization source files.

The reference is Torch 2.15.0+cpu, git d0f2af8b66b20da4baa50644c0cd3f887a2eae2e, CPython 3.12.16, **AVX512 with one thread**. The native worker used CPython 3.14.4. The preserved CPU diagnostic records a one-ULP difference for forced AVX2 on a non-last-axis case; normalization494 is specifically bound to the recorded AVX512 path.

Original baseline **0/494** and first-candidate **467/494** failures remain intact, including complete reports, frames, owner/replay evidence and failed-image identities. Final original and public comparisons both have 45,614 bytes, SHA-256 **b1381225f10a8b952a1002672e96c8be37fb000933d1d87046488d946735b10e**.

## Additional original gates on the same image

These separate, actual same-72f205d8 executions are included with their complete source/client/cold bindings and original controls. They are not claimed as reruns inside the normalization494 public entry.

| Gate | Actual evidence |
| --- | --- |
| Broad numerical/protocol | 2,130 numerical + 14 protocol cases, all 23 phases; 358,756 fields, 2,134 sessions, 195,636 frames, 2,114 saved-frame replays |
| Identity | 16 cases, 1,016 fields, 1,950 frames, 80 audits, 16 complete replays, zero differences |
| Copy36 | 36 cases, 36 complete-owner first-query checks and 36 post-backward checks |

All original environments, predicates and deadlines remain intact. Copy36 retains its original ATEN_CPU_CAPABILITY=avx2 and thread settings; this does not change the separate AVX512 normalization reference. These results are not transferred to any later combined source/image.

## Execute the public entries

Use absolute paths, the exact compiler/linker and Python/Torch identities in CONTRACT.json and RUN_CONTRACT.json, and fresh output directories. Create the common output parent first. The checkout must contain this package and its complete parent namespaces.

~~~sh
REPOSITORY=/absolute/checkout
PACKAGE="$REPOSITORY/tools/current_runtime/normalization_modules_r46_v1"
OUTPUT=/absolute/new-output-parent

/usr/bin/python3 -I -B -S "$PACKAGE/reconstruct.py" \
  --repository "$REPOSITORY" --output "$OUTPUT/source" \
  --source-inputs-sha256 085c01f9313952f1118f1a87dac2ff67aa185445f6c18ad4f9dd5df019dfbb0f

/usr/bin/python3 -I -B -S "$PACKAGE/build.py" \
  --source "$OUTPUT/source/candidate" --client14 "$OUTPUT/source/client14" \
  --compiler /absolute/stack-module-compiler \
  --linker /absolute/stack-linker-session --output "$OUTPUT/cold" \
  --source-inputs-sha256 085c01f9313952f1118f1a87dac2ff67aa185445f6c18ad4f9dd5df019dfbb0f

/usr/bin/python3 -I -B -S "$PACKAGE/run.py" \
  --source-directory "$OUTPUT/source" \
  --native "$OUTPUT/cold/native/heptatorch" \
  --torch-python /absolute/oracle/bin/python3.12 \
  --torch-package /absolute/oracle/lib/python3.12/site-packages/torch \
  --output "$OUTPUT/qualification" \
  --execution-inputs-sha256 cae11421f300e917fe2634e7cf73576f17e15b6ebc5293faa23ffec3f06df539
~~~

These immutable subset pins were used by the actual successful public execution. Final INPUTS.json also covers publication records. The entries alternatively accept --inputs-sha256 with the verified full INPUTS.json digest from the publication handoff. All shared executable/input bytes remain identical.

The cold entry starts all 44 compilers and the linker anew and checks requests, exits, full streams and all 48 whole products, with no reused objects. Qualification rechecks complete source/client/inverses, cold receipts/products and nine physical input fields.

## Restore all preserved evidence

All repository files are UTF-8. Binary images, cold products and complete evidence are carried in SHA-bound base64 chunks with complete member indices. The three archives preserve original private work/failures, same-image original regressions, and actual public source/cold/494 execution. Selection records identify reconstructible duplicate source/client trees and restored parent archives omitted from duplication. Every original frozen directory remains untouched.

~~~sh
/usr/bin/python3 -I -B -S "$PACKAGE/materialize_evidence.py" \
  --repository "$REPOSITORY" --output "$OUTPUT/evidence" \
  --archives-sha256 203eb61fb8c8ee4d15e6c6de28a2c7306884f47c8e8e00da898d31c9f378039b
~~~

This entry verifies all part and archive bytes, member names, complete file bytes and modes. EVIDENCE_RESTORE.json records an actual restore followed by independent complete member readback. QUALIFICATION.json, AUTHORITIES.json, reports/ and ARCHIVES.json carry exact pins and durable job identities.

This bounded CPU/build-specific qualification does not assert all normalization inputs, all operator contracts, complete Complex AD, the full original 35 broad suites or a complete PyTorch rewrite.
