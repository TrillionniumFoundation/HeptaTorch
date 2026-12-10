# Final1119 mixed tests: source and reference checkpoint

This checkpoint publishes frozen test sources, complete source inverses, executed source-control reports, the actual 4,014-case PyTorch reference report and mutation policy, and the two final1119 dependency controllers. It does not claim a final1119 native numerical PASS. Both controllers wait for the same authoritative successful two-cold build before admitting any native image.

## Fixed candidate and execution

- Candidate directory: `tools/current_runtime/integrated_activation1119`
- HIA source SHA256: `a34c68c178956dab15d130ace1fae98b6465c6548ab255b6a80409e48e3d2a17`
- Project SHA256: `133597d8e6b774081b44d72bc9b7631991539a7c833ec7d4c8b78e40bca97bf0`
- Source contract SHA256: `027193c3e00baaf07470d8e9b0ec78eb7d1fa103940d2c84c5c1e12686be839a`
- Actual function count: 1,119.
- Sole cold job: `1a260f365c8-10ced-507f`.
- Original 1,092 -> pure replay -> two resource cases: `1a2611fc371-10ced-52e6`, using the parallel-v2 Python and its own strict-oracle.lock.
- Additional 844 -> pure replay -> new 4,014 -> pure replay: `1a2611ff426-10ced-52ec`, using the parallel-v3 Python and its own strict-oracle.lock.

The execution contract pins 101 complete source files. This batch includes its 87 files owned by this work, plus the three execution files. The other 14 original1092/reader adapter files are listed as exact dependencies and are published by their owner. Sources and gates are not changed by the controllers. Three explicit candidate sealers bind the actual successful cold receipt, both build receipts and both complete ELF images before generating their final source contracts. An unknown source-only native digest is never accepted as an actual image identity.

## Actual reference result

The complete reference job `1a260f9f54b-10ced-50e0` ended with authoritative exit 0, complete durable output and no stderr.

| Family | Cases |
| --- | ---: |
| Numerical/layout matrix | 624 |
| SavedTensor mutation | 1,392 |
| Release and alias lifetime | 810 |
| Rejected-packet rollback | 1,188 |
| Total | 4,014 |

The reference made 6,908 backward attempts: 5,826 successful rounds and 1,082 actual SavedTensor version refusals. Its original 11 provenance checks passed; all 12,567 installed Torch members were checked before and after execution. The ordered mutation policy is frozen from those observations. The final native run must independently reproduce every decision.

The new graphs include GLU with split output shape, PReLU with input and weight gradients, and nan_to_num with saved-input and parameter semantics, together with the existing activations. They include shared weight/storage graphs, same leaf-root aliases, non-contiguous and singleton layouts, repeated backward with earlier gradient aliases retained, mutation, pre-backward release, and complete rollback checks. The old 1,092 and 844 corpora and their numerical comparators remain intact. The original 1,092 corpus includes all 244 earlier ownership/layout diagnostic cases.

This reference run used the already admitted 1083 pair only for read-only source/reference custody. It executed neither that native image nor a compiler. It transfers no native numerical qualification to 1119.

Reference report SHA256: `3eca47a911126d767a639a89d02226b6bf1d4872ebafa1dd8909cc354f7aa2d4`.
Policy SHA256: `c34c3fc1fb71070d177f5e7db0a1d33125192cd99e068e77bb64dc404ffc02fc`.

## Preserved observer defect and narrow v2 correction

The original native observer would release `root` and `weight_root` twice when both labels denote the same public handle. A complete source-level census identified 152 such cases among the 810 release fixtures; the first is index 2075. No v1 native PASS is claimed. The v1 sources, complete reference result, and exact counterexample census remain preserved.

V2 changes only the pre-backward release portion of `_execute_primary`. A repeated release is skipped only after exact handle identity, the declared alias group, and the actual reference's same-Tensor/shared-storage facts agree. Each label still receives the stale-handle rejection check. The final deliberately duplicated release still must fail atomically. All other gate functions, all 4,014 fixtures, the ordered policy, numerical comparison, whole-Owner error checks, and forward-after-action equality remain byte-identical.

The actual release-control job `1a2611691fd-10ced-5254` executed all 810 reference-derived release plans through the source observer model. V1 reproduced 152 failures; v2 passed all 810. Five changed guard conditions were rejected. These are source-model results, not native qualification.

V2 gate SHA256: `2966ab3346766e3dcb8ea01a5077c50532165e021c19fb8a7f96a612b521d49b`.
V2 producer SHA256: `22ff1ec11b488ac6d5a1e426cfbb79e1183e7f8a455d50c0c295b62606b21178`.
V2 pure reader SHA256: `52dfce72e4f0a0c7a136fc22982d725dec5b6a4092aa845c24daa2501077e48f`.

An independent read-only audit generated and checked all 10,286 actual operation command shapes, verified the PReLU/GLU/nan parameter positions, complete single-function inverse, reader state fields, full Owner bytes, and frame consumption. Its actual report is included unchanged. It grants no native credit.

## Completed source checks

The included original gate source controls contain 44 refusals. The first cross-op qualifier/reader derivation contains 23 source controls. The 844 identity derivative contains 23 controls. The unchanged resource-v4 observer and reader reproduced all 35 budget/source controls. Each final candidate sealer has 40 actual guard-model controls and a complete inverse to its original sealer. The controller source preflight passed both branches and all 101 input hashes. Complete authoritative terminal objects are included; these checks must not be counted as native tensor cases.

The resource-v4 observer, actual pressure requirements, source order and pure replay predicates are byte-identical to the previously qualified 1083 version. It still requires at least one successful pressure allocation, actual status 3 for the pressure and two backward transactions, complete Owner rollback, and recovery on the same graph and retained gradient aliases. Final1119 must execute this gate again on its own image.

## Publication scope and retained physical records

This publication contains UTF-8 source, inverse, policy, control, review and small receipt files. It does **not** contain the complete reference JSONL, captured source tree, installed-wheel custody files, any complete native evidence archive, or any native result not yet produced. The physical reference directory remains:

`/home/qq/heptatorch-work/20261210-96be4b2d/integrated-activation1119/cross-ops-reference-v1`

The complete reference JSONL digest recorded by the successful producer is `76556ad03252711ebb11d69e58e19d0a9971a12d87a597d554548eb24ca8612a`; the complete source-input manifest digest is `1311190bc065ec7853d1ee62b75d706ccfb169016b6c11b1f12deae265e72a70`. The included physical-retention record states the exact paths, byte sizes and source of those digests. A path or hash is not an upload of its contents.

Final1119 native execution and complete pure replay remain separate required outcomes. These bounded F32 gates do not establish complete PyTorch coverage, higher-order autograd, other dtypes, devices or all operator families.
