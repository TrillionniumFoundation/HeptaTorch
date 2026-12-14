# Whole-PyTorch HIA rewrite: execution and acceptance plan

## 当前统一实现继续顺序

已将实际完整CI成功的2019实现及最新main最终证据作为第二父完整引入，细节见[统一实现与验证边界](combined2019-integration.md)。继续完成原大ZIP流式独立验证、把transpose_copy168移植到统一基线、proc_text EOF修复独立环境门、own1565实际冷构建，再推进自动反向图遍历与梯度累加。当前默认800／15保持，完整PyTorch合同验收仍0／2590、0／688、0／17。以下历史工作计划保留其原上下文。

## Objective and source of truth

Complete the entire pinned PyTorch v2.15.0 project in native HIA, preserve upstream behavior, then retire replaced implementations and redundant process versions. The upstream commit is `31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457`. Keep **2,590 native declarations, 688 derivative declarations and 17 full subsystem contracts** in the target.

Resume from current Git heads/open PRs, [`full-acceptance.json`](../compatibility/full-acceptance.json), the capability inventory, [current audit](current-audit.md) and actual source-bound reports. Newer checked-in results take precedence over chat snapshots. Preserve concurrent work and publish with expected-head leases.

The canonical application is `tools/current_runtime/source/`; its manifest is authoritative. The current candidate has800 core functions /15 units and requires the unchanged **35 groups /16,365 finite cases**, including separately executed Generator probes, plus the separate mandatory **public F64 view gate:1,124 cases /1,175 sessions**. Record the actual complete result, never the sum of unrelated partial successes.

## Complete active integration

### Current integration work

The latest published HIA source is the **1556-function floating view VJP** in
[`tensor_rankn_floating_view_vjp1556_source_v1`](../tools/current_runtime/tensor_rankn_floating_view_vjp1556_source_v1/README.md).
It adds F32/F64 width-correct storage bounds, offsets, zeroing and raw seed scatter.
The whole1556→1555 inverse, original parser/30 units, eight SSA bodies, two wide
cases, two real late rollbacks and two real Version0→1 readonly/release probes
passed. The remaining46 model run lost its recoverable session after an executor
change, so those incomplete results are not claimed. Its own SOURCE, cold,
reference and native gates remain open. Preserve the fixed1555 qualification
inputs while advancing this distinct successor.

The frozen1555 candidate remains in
[`tensor_rankn_typed_view_vjp1555_source_v1`](../tools/current_runtime/tensor_rankn_typed_view_vjp1555_source_v1/README.md).
Its complete 1555→1554→1542 inverse has been checked; the old 24 finite model
records remain attached to 1554. The new readonly lookup has its own Version0→1
comparison and eight complete Owner records. These do not constitute a general
backward or full derivative implementation.

Continue these concrete implementation and execution tracks in parallel:

1. The isolated **1524 fixed60 v2 preparation163e2** succeeded with complete
   original H and five whole physical outputs. Its267 frozen sources and384-input
   ledger are independently bound; preserve original16030 failure evidence.
   Execute the frozen114 positive/18 refusal SOURCE controls, then the own-image
   native gate with all57 numerical cases, two broadcast refusals, one reference-only
   refusal,2469 planned snapshots and the unchanged83 protocol transactions.
   Complete the separate original strict-leaf cases32–35.
2. **1542 own cold16093** now has complete original process and physical
   readback: 30 newly compiled objects, one link, seven whole physical files,
   eight independent file infos and the exact 227→229 input census. Bind the original
   cases36–39 qualifier to that exact SOURCE/cold result, then run its full
   lifetime, mutation, rollback and release-order checks. The ELF has not yet
   executed Tensor qualification.
3. Complete **1555 fixed24 reference and native qualification** against the six
   pinned upstream sources and unchanged frozen recipes. Prepare its own SOURCE
   and cold build; neither 1524 nor 1542 native results transfer to 1555. Continue
   missing AD implementations while independent qualification runs.
4. Complete the remaining46 **1556 floating VJP** local cases, retain full Owner
   originals, and prepare its own source/reference/native qualification. Finish
   overlapping-view accumulation and general backward scheduling as distinct
   implementations with their own complete source and behavior checks.

The implementation scope is still a bounded CPU subset. Full Tensor/Storage and
dtype/layout semantics, unrestricted views and mutation, general/higher-order AD,
public frontends, NN/optimizer state, serialization, accelerators, distributed
execution, compiler/export, data pipelines and platform packaging remain in the
full target. The priority table below continues to apply. Do not replace these
requirements with the number of internal HIA functions or finite passing cases.

### Historical active-successor snapshot (2026-12-10, America/New_York)

The fixed target remains 2,590 native declarations / 688 derivative declarations /
17 full subsystem contracts, with full closure **0 / 0 / 0**. Internal HIA
function counts do not change those denominators. Keep the canonical 800 entry
until a successor actually completes its complete admission gates.

* Canonical 800 has complete independently read-back hosted evidence for the
  original 35 groups / 16,365 cases and the additional 1,124-case /
  1,175-session public F64 view gate. Historical pending-800 statements below
  remain chronology only.
* Owned source `3d93d169de26d3727d8b6477ecb98c516437d0df5d2c59fa26d7f4f24f244861`
  and ELF `b2c6364923a1cce4b92e5415243fcbc1831f80c8454f50939d939e2ae21bb68b`
  passed the exact original eight cases 64–71, 16 successful backwards,
  1,404 frames and complete 328-Owner readback. Its complete publication
  preserves 4,163 logical records / 378,167,253 bytes. Fixed official dependency
  bytes are explicitly external and were reverified separately. This does not
  qualify all original 4,014 cases or any later candidate.
* The grad_fn/mode and final view/Saved layers have all 43 production files and
  35 complete evidence files published. Final source
  `9e65a4c25fd460a340ff76867eb41c07ae8d00bc1a04f8c4c5bd77ad73d6fe36`
  passed 24 physical compilation units, 54 local complete-source mutants /
  108 refusals and the complete 1,124-input inverse back to the original 800.
  Its one existing two-cold-build job remains authoritative; do not start
  duplicate builds or substitute an older ELF. Original76/mode, mixed1092,
  RReLU, Mish, PReLU and nan_to_num qualify only this new actual image.
* PReLU and nan_to_num final-source admission passed with all original
  23 / 20 qualification files unchanged apart from explicit candidate
  identity contracts. Execute the original 11,152 / 9,872 main cases,
  57 / 204 refusals, 103 / 43 lifecycle cases and two resource cases per
  component, then the complete independent physical readers. Their unique
  existing controllers wait for the same final cold-build result.
* Expm1 preserve source
  `649ecc98f4077218d774096e7860e5e7669db6ade4c4a55d2478d9b01177ffdb`
  repairs graph 82 admission to the previous-incoming preserve path;
  all other 1,103 function bodies are byte-identical. Its source admission
  passed 24,832 complete marker models, 271 mutants / 542 refusals and
  23 compilation units. The published 43-file source/qualification/small
  evidence set explicitly does not contain its full raw execution archive.
  After its existing unique cold build, execute unchanged original cases
  4,080–4,095, then all 6,394 main cases and 42 lifecycle cases with complete
  pure readback. Retain the original case-4,082 failure. The separate C/F
  forward/backward resource supplement keeps the original allocation formula,
  margin, pressure bound, complete-Owner and same-graph recovery conditions.
* Historical strict sqrt mismatches already have measured EXHA packet and
  tensor successors: original strict55 numerical checks passed on the packet successor;
  its original CI reader failure is retained and a separate corrected reader
  passed without reclassifying that failure. 279 cases / 620,524 elements plus complete independent readback passed
  on the tensor successor. All 31 contracted EXHA bodies are byte-identical
  in final 9e65 source and its native_f64_sqrt routes to EXHA. Preserve the
  original RNE failures and exact CPU profile constraints. Source inheritance
  is not a transfer of old ELF qualification to the final candidate.
* Fixed1009 hosted run
  [48644810491](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/48644810491)
  completed successfully on commit
  `138401f2702333247e2cf610e37011d8838fcf6d`; its full independent original
  artifact readback remains outstanding.

Continue substantive native implementation while these independent gates run.
The final 1,177-function dispatch has no F32 rsqrt; a separate rsqrt source layer
is now implementing native forward, Saved result and first backward against
the fixed upstream arithmetic order and reference. Do not mutate frozen 9e65
inputs or credit this new layer with numerical qualification before execution.

For complete published scope and stable evidence links, use the
[current README status](../README.md).
Retain every old failure, unchanged numerical predicate, runtime refusal,
source inverse, physical Owner and EOF requirement.

### Native extension execution on 2026-12-08

The separate extension projection now has a complete **919-function /17-object**
native execution. All **30 declared matrices** passed on the same two cold-built
images, with source `04fbb49dc6502aa1ff217c8e91d48fdefb293b7b5330e1975045f1ca1058a9bb`
and ELF `d7ef73c6150ede03d70831d449b1cc63a38f87bd7ce437166d891c8ec376fd9b`.
The original 29 matrices retain their expectations and actual old predecessors.
The additional F32 default Hardtanh/ReLU6 matrix has852 cases,622 first backwards,
38 runtime controls and all11 executable-oracle checks. Its standalone execution
and a separate176-case audit, including96 retained-view-gradient checks, also
passed. Two real output-layout defects were repaired in HIA; original numerical,
compiler and audit-harness failures are preserved with their complete outputs.

The implementation and shared gate were published in commits
`c023e330cf0eafda9bd5a2cebe9ae27dc835c76e` and
`e674253ba0ae1c37f5063f8ae44ca7c76563acd1`. Follow the
[shared gate and its evidence](../tools/current_runtime/clamp_activation_integration/README.md)
and [component record](../tools/current_runtime/clamp_activations_f32/README.md).
The independently executed909 predecessor also passed all29 matrices; its result
does not substitute for the new919 execution. Four inherited matrices do not
publish a numeric `cases` field; retain that fact instead of inventing a total.

The parameterized F32 Hardtanh successor is implemented and passed3,160 cases,
1,784 successful backwards,288 forward refusals,44 backward refusals,74 runtime
controls and83 source controls on two identical927-function/17-object cold builds.
It was published in `cb98ed762195655a7f6ce48691b442f5bb22fc41`. Its complete31-matrix
shared-image execution and independent second readback both finished successfully
on the same927 source and ELF; [the exact run and readback](../tools/current_runtime/parameterized_hardtanh_integration/evidence/native-execution-20261208/README.md)
were published in `047196dc8f959c956bc19fc6fd67f24bc0398970`. The native source
retains both raw binary64 bounds and their original validation order. The
[complete eight-directory component archive](../tools/current_runtime/parameterized_hardtanh_f32/evidence/native-execution-20261208/README.md),
including9,539 original files and the actually exercised offline verifier, was
published in `4526402a690e94e6bba12e8bbdb7751afc390028`. Full31 archive publication
remains separate and is not represented by these smaller reports.

The exact919 hosted [run48146296405](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/48146296405)
completed all30 native matrices and artifact finalization. Full independent
readback of that hosted artifact remains outstanding; the separate ai395919
archive has its own complete original-byte audit.

The first strict canonical927 F64 migration passed all1,124 tensor cases but
failed its original packet control session. Four old request roles require
explicit successors: two Half/BF16 operations are now supported and opcode125
is now a registered convolution entry. The stricter live-view successors then
exposed a real Half owner-audit defect, preserved as a separate failed run.
An isolated one-function HIA repair has cold-built on the933-function binary64
LeakyReLU successor. Qualify its full live-view and corruption behavior, then
run all32 extension matrices and the original canonical35/F64 gates on the same
final admitted source. Preserve both original failures and every numerical,
owner, reference-custody, transaction and EOF assertion.

Canonical800's complete hosted artifact has now been independently read back:
35 groups/16,365 cases and the additional1,124-case/1,175-session F64 view gate
passed on the original800 image. The [published audit](../validation/current-runtime800/native-execution-20261208/README.md)
retains exact source/ELF/build/checkout identities, all original predicates and the
four separate strict sqrt failures. Its541 input mapping was checked before the
two current state ledgers were annotated; executed ledger snapshots are retained.
No successor receives this historical numerical qualification. A927 successor
must actually execute the original35 groups and F64 view gate, in addition to all31
extension matrices, before it replaces the canonical application.

These finite qualifications add no production full-contract verifier and close
none of the17 whole-system gates. Preserve the complete declared target while
implementing and qualifying the remaining native behavior.

### Canonical application admission and retained history

The numbered chronology below retains the original admission requirements and
prior observations. Its old pending800 execution statements are superseded by
the complete independently reviewed run recorded above. Those requirements
remain mandatory for any new successor; none is waived or reduced.

The exact `e9444902df9878060ab389a70ee957c1b7f4a887` main775 run passed all 29 focused groups / 13,851 cases. Its [original source-bound review](../validation/current-runtime775/EXACT-MAIN-REVIEW.md) and qualification plan are retained as historical records; the active current800 candidate requires its own complete run.

1. PR48 is merged at `6a031f2d1a25e5c4ccbc1efc3dc13bd71175544e`. Its actual765 image passed24 groups/3,845 cases, all ten head checks and complete independent original artifact readback. The merged tree exactly matches the tested tree; see [the fixed review](../validation/current-runtime765/ci-review.json).
2. PR49 and PR50 are now merged at `e4d43b8fa4b4749ff2b5638cb70608959cc9633c` and `094abcd2b69c64041c879d489ef602a0ab6187c7`, after independent complete25-group/4,250-case runs, all13 exact-head checks and full original-artifact readback. Their merged trees equal their tested trees. Preserve the earlier original495-case admission failures. PR51's original26-group/5,446-case execution passed, but final artifact metadata GET returned404. Its repair `8a93be6867d6e12877b8645068decfc3b78ede71` adds bounded same-identity metadata retries with23 passing transport tests; its new26/5446 run, all13 exact-head checks, complete original Current/Native/observer archives, cold builds and separately linked Generator probes passed. PR51 is merged at `e1a2f67e894b3d9b823e9fbcc5dfc79e12275757`; merged and tested trees are both `512127e458e9778513bb1eb830304f82cbac25fc`. The800 candidate retains this repair through its797 predecessor. Preserve all original failed runs and artifact identities.
3. PR55 is merged at `e9444902df9878060ab389a70ee957c1b7f4a887` after all six workflows /16 checks and complete original Current/Native artifact readback; its tested and merged trees are identical. PR52–54 are closed by ancestry, and their original failed runs remain preserved. At this audit snapshot PR56's Current workflow is still running on the797 predecessor; do not mark it merged or accepted. The800 source/ELF/manifest and pending qualifications are fixed in the [active plan](../validation/current-runtime800/qualification-plan.json). Local800 public-view execution and complete independent replay cover1,124 tensor cases /1,175 sessions,852 accepted geometries /272 errors,55,530 frames /391,786 assertions /30,180 Owner reads. These remain exploratory because complete strict installation provenance is absent. Run the new strict view producer and pure qualifier with the same actual build-receipt SHA, then supply `--f64-view-directory` to the original35-group coordinator as documented in [current-runtime.md](current-runtime.md). All29 prior groups/13,851 cases, signbit97, typed_index_select866, indexed_f32331, forward_nograd462, join_forward414 and spatial_forward344 remain mandatory on the same new image. Require all11 original provenance checks, complete official wheel/install bytes, before/after executable mappings and complete raw frame/owner/process/EOF readback. Preserve the original joint-RECORD forgery and mapping counterexamples and require their rejection.
4. Preserve every failed attempt. PR52 failed public_f64_logical192 preparation; its7795 passed cases do not qualify the whole27 gate. PR53 failed Bool27/Integral24/F32-Sum17 source admission before native cases; its25 passed groups/13007 cases do not qualify the whole28 gate. The shared stale source-helper pin was repaired and qualified in PR55; preserve its original strict native-executed check and execute all affected groups plus full35 on this successor anew. Preserve earlier same-F64 NaN failures and all setup/transport/harness failures separately from actual native observations.
5. Verify historical143 tracked-source retirement on the final tree. The candidate inherits the removal of481516 bytes of old source, the fixed restorer/manifest/16 controls, all original Native107/F64/RNG8 test steps and the repaired test-storage-objects restore prerequisite. Current CI must actually verify source absence before and after qualification; PR53 did not execute its last two guards after its failure. Legacy CI must actually restore from absent source/cache. The RNG consumer now reuses the exact current rng03 object for all185 original cases and no longer restores143; its strict new-tree CI is required. The F64 consumer now has a current-object successor linking all15 actual current objects, with3 symbol-only original adapter bodies and11 byte-identical current bodies. Its797-bound CPython55/RNE55/18integer controls/5sqrt diagnostics passed locally; these do not qualify800; exact-tree strict PyTorch and pure artifact readback are required before retiring the original F64 workflow. Complete semantic migration of Native and explicit historical Make consumers remains unfinished.
6. Before admitting800, require a new strict view gate and the complete35-group run, all exact-tree checks and complete original artifact readback; verify the remote merged tree and publish with an expected-head lease. Preserve PR54's complete29 failures and PR55's admission repair independently. Keep one active800 qualification plan and15 active source units. The unpublished799 candidate plan is the only newly removed process file:7,804 bytes, identified in the [retirement summary](../validation/current-runtime800/retirement.json), with exact bytes and mode recovered and checked from the existing checkpoint. No published historical evidence or remote file was removed. Keep797 and earlier execution evidence at their existing identities. All87 original F64 entry requests remain:61 refusals,24 prior numerical successors andtwo view successors. The expected new F6448 census is3,285 frames /18,069 assertions /631 Owner blobs, derived from actual two-request deltas of+26/+146/+5. This measurement did not run the full87/48/35 and cannot replace those gates. Keep the old dtype-f64 workflow until its current-object replacement has actual strict reference and complete original-artifact acceptance; Native and historical Make consumers still depend on legacy source recovery.
7. The full-contract admission mechanism is implemented and tested, but its production verifier registry is empty. Implement native contracts and independent complete verifiers before registering targets and changing closure counts. The30 denominator/false-claim controls and25 admission-fixture tests qualify only the framework, not any PyTorch declaration.

## Native implementation order

Independent work may proceed in parallel when it does not assume unfinished dependencies.

| Priority | Implementation | Required evidence |
| --- | --- | --- |
| 1 | General Tensor ABI, allocator/Storage lifetime, schema/dispatch/meta and dtype/layout iteration | Full-contract shape/dtype/aliasing/mutation/error/resource tests and declaration-level qualification |
| 2 | Remaining operators, promotion, indexing, views, out/inplace | Independent complete overload/backend/layout comparisons |
| 3 | Public frontend, Module/Parameter/buffer trees and full AD | Real application behavior; forward/higher-order AD, hooks, custom functions and transforms |
| 4 | Optimizer/RNG services and durable serialization | Training, checkpoint/restore, aliases, state_dict, failures, interruptions and retention |
| 5 | Device allocation/transfers/streams/events and native kernels | Actual required hardware or identified emulator, synchronization and errors |
| 6 | Distributed, compiler/export, data pipelines and platforms | Multi-process/device behavior, graph/export, worker lifecycle and installation |
| 7 | Final upstream/application/performance/resource acceptance and retirement | Independent full review of all 17 contracts, then migration/deletion of replaced active paths |

The current acceptance checker validates accounting and source-registered complete-contract evidence. Full native/derivative/system closure remains **0/0/0**, and the project remains **HOLD**. Its production registry is empty, so all full qualification counts remain zero. Implement full-contract runners alongside the missing native functionality before closing complete gates; editing status metadata is insufficient.

## Evidence and cleanup

- HIA executes numerical kernels, gradients, state changes and runtime services. Python/Torch references and bootstrap hosts retain their explicit roles.
- Bind results to exact source, toolchain, image, inputs and oracle. Keep original failures/stopped runs unchanged and rerun affected gates on new images.
- Derive expectations independently and fix tolerances before measurement. Exact source inverses complement actual execution.
- Retain complete declarations and all required platforms/layouts/backends. Finite CPU success does not close an entire subsystem.
- Delete a source/archive only after migrating and verifying its live consumers. Retain licenses and required reference/bootstrap inputs; keep completed process narratives in fixed Git history.
- Continue substantive implementation while full requirements remain open. Status polling, repeated audits, stubs or reduced targets do not complete this work.

`make acceptance-status` checks target accounting. `make full-acceptance` remains unsuccessful until full native contracts and independent verifiers are complete.
