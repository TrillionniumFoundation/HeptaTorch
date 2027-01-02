# HeptaTorch

HeptaTorch develops a PyTorch-compatible runtime in HIA. Its numerical kernels compile to a native Linux x86-64 executable; a Python client supplies the public interface and transport. The current offline release contains **4,634 HIA functions across 64 units**, including SGD, Adam, AdamW, RMSprop and Adagrad.

The full PyTorch rewrite remains in progress. The [frozen acceptance contract](compatibility/full-acceptance.json) tracks 2,590 native schemas, 688 derivative declarations and 17 complete subsystems separately from individual implementations and finite test cohorts.

## Install and run

The **e157e693 / 18640706** release contains the complete HIA source package, native executable and unified client. It installs without network access on Linux x86-64 using Python 3.

```sh
python3 -I -S -B runtime/currente157_public_optimizers_release_v1/INSTALL.py --output "$PWD/.heptatorch-e157"
python3 -I -S -B runtime/currente157_public_optimizers_release_v1/ENTRY.py --package "$PWD/.heptatorch-e157/package" check
python3 -I -S -B tools/current_runtime/currente157_public_optimizers_release_v1/validation-controls/CHECK_INSTALL.py --installed "$PWD/.heptatorch-e157" --entry "$PWD/runtime/currente157_public_optimizers_release_v1/ENTRY.py" --output "$PWD/.heptatorch-e157-smoke"
```

Use new output directories. Installation verifies **130 files / 51,045,327 payload bytes**: the complete source and client, native image, LICENSE and NOTICE. Keep all 48 archive parts and three entry files. The final command checks the installed source and runs the original F32 and BF16 SGD smoke cases through the installed executable.

The [installation guide](tools/current_runtime/currente157_public_optimizers_release_v1/README.md) describes the package and actual checks. [The release identity](runtime/current-release.json) records exact source, image, client and validation scope. [Checkpoint 241](reports/checkpoint241-root-review/ROOT_REVIEW.json) publishes the package; [checkpoint 242](reports/checkpoint242-root-review/ROOT_REVIEW.json) promotes it to the default.

### Native SGD example

```python
from pathlib import Path
import struct
import sys

installed = Path(".heptatorch-e157").resolve()
sys.path.insert(0, str(installed / "client"))
import heptatorch as h

with h.TensorSession(installed / "bin/heptatorch") as session:
    shape = (1, 2, 1, 1, 1)
    parameter = session.from_bytes(
        struct.pack("<2f", 1.0, 2.0), shape,
        dtype=h.float32, requires_grad=True,
    )
    gradient = session.from_bytes(
        struct.pack("<2f", 0.5, -0.25), shape, dtype=h.float32,
    )
    parameter.grad = gradient
    optimizer = h.optim.SGD(
        [parameter], lr=0.25, momentum=0.5,
        weight_decay=0.25, maximize=True,
    )
    optimizer.step()
    print(struct.unpack("<2f", parameter.to_bytes()))  # (1.0625, 1.8125)
```

## Verified current image and installation

| Component | Observed result |
| --- | --- |
| HIA source | 4,634 functions, 45,030 blocks and 213,070 instructions across 64 units |
| Native build | 64 compilations and one link; 16,666,624-byte executable |
| Image identity | SHA256 `186407062da0988707d881e886854680d524a4cd43e00c314d009e1636392ca6` |
| Original image limit | 16,777,216 bytes; 110,592 bytes remain |
| Whole machine inspection | All 64 objects and 27,263 imported calls; required stack 471,696 bytes |
| Offline installation | All 130 files restored, verified and read back |
| Installed native smoke | F32 and BF16 SGD; both cases and all 64 frames pass |
| Installed unified client | Transposed Half Adam case00: 9 stages, 795 frames, 3 native updates and 9 public53 checks pass |

[Formal CI run 53215639530](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/53215639530) passes source restoration, the complete native build, whole machine inspection, cgroup/process joins, lossless log output and artifact retention. Its executable exactly equals the release image. The aggregate memory cap remains 4 GiB; native and machine-inspection peaks are 330,665,984 and 299,790,336 bytes. Independent readback covers all 768 artifact members and all 62 original log files.

Package construction and installation pass in 4.309232 and 2.002352 child CPU seconds. The installed smoke passes in 3.669706 child CPU seconds; the unified-client case passes in 4.324702. Both application checks retain the original 90 CPU / 120 worker-wall / 150 outer seconds and 2 GiB limits, exit zero, complete both output streams and finish cleanup.

Case00 uses the installed client with the original native executable path whose bytes equal the release image. The two smoke cases separately verify the installed binary path. The original fixed Torch reference and numerical comparisons remain unchanged.

## Fixed optimizer cohorts

The same e157 native image passes these independently executed cohorts:

| Cohort | Cases | Lifecycle stages or states | Frame pairs | Public53 checks |
| --- | ---: | ---: | ---: | ---: |
| Half/BFloat16 Adam and AdamW, ranks 0/4/5 | 12 | 108 stages | 8,568 | 108 |
| High-rank layout Adam and AdamW, ranks 5/17/64 | 12 | 108 stages | 9,540 | 108 |
| Adagrad | 20 | 180 stages | 13,482 | 180 |
| Low-precision SGD | 20 | 140 states | 14,816 | 300 |
| RMSprop | 20 | 180 stages | 14,198 | 180 |

Both Adam cohorts use the unified release client. The other three use the preceding client; their SGD, Adagrad and RMSprop method bodies are byte-identical to this release. The [complete client relation](tools/current_runtime/currente157_public_optimizers_release_v1/CLIENT14_COMPLETE_INVERSE.json) preserves both full files and the exact changes: removal of the obsolete high-rank Half/BFloat16 Adam guard and its associated documentation update. The other 13 modules and all other method bodies remain unchanged.

The high-rank Adam repair retains the existing geometry, gradient audits, generation checks and release rules. The fixed cohorts cover their declared layouts and lifecycle cases. Complete original scope and records are retained:

- [Adam12](tools/current_runtime/adam_lowprecision_rankn_v1/scoped-rebind-native12-v1/COMPLETE_DELIVERY.json).
- [High-rank layout12](tools/current_runtime/adam_lowprecision_rankn_layout12_native_v1/complete-e157-originals-v3/COMPLETE_DELIVERY.json).
- [Adagrad, SGD and RMSprop](tools/current_runtime/e157_adagrad_sgd_rmsprop_complete_custody_v1/COMPLETE_DELIVERY.json).
- [Local native build and machine inspection](tools/current_runtime/adam_lowp_rankn_e157e693_native65_machine64_v1/COMPLETE_DELIVERY.json).
- [Formal CI](tools/current_runtime/typed_lowprecision_optimizers_ci_v1/actual-ci53215639530/COMPLETE_DELIVERY.json).

Earlier 8b83 F64, repeated-parameter and installed48 results retain their original image and client identities in the previous release record linked from [current-release.json](runtime/current-release.json).

## Current development

**Compact compiler.** A one-function HIA emitter change implements short RBP displacement encoding. The other 127 function bodies and all 128 ABIs remain unchanged. Source verification covers 39,456 actual phase cases; all 17 bootstrap processes pass and both self-hosted generations are byte-identical. Rebuilding the unchanged e157 runtime produces a **16,252,928-byte image**, saving **413,696 bytes** and leaving **524,288 bytes** under the original limit. The separate image passes whole 64-object machine inspection. The paired comparison now passes all 128 actual objects: 2,580,494 instructions, 81,714 branches, 52,640 direct calls and 27,263 imported calls. Its only encoding changes are 137,700 legal RBP displacement reductions; both complete linked images are reconstructed and verified. [Checkpoint 243](reports/checkpoint243-root-review/ROOT_REVIEW.json) retains the original results. Application and formal resource qualification for this separate compiler candidate continue. The default release uses the qualified MOV32 image.

**Native StepLR.** The 4,648-function HIA candidate now passes the complete source gate, a fresh 64-object build plus link, whole machine inspection, and **all 6 public cases / 47 stages** against the fixed Torch reference. The application performs **63 native scheduler commands, 16 SGD updates and 47 successful object audits** over 1,071 complete frame pairs. HIA performs LR multiplication, coefficient evaluation and signed epoch progression; the client is now a real `optim` package with `optim.lr_scheduler.StepLR`. Its SGD group handling matches the observed distinction between a rejected negative constructor default and accepted finite signed group learning rates. The [complete StepLR delivery](tools/current_runtime/optimizer_scheduler_v1/V6_NATIVE_CLIENT_APPLICATION_DELIVERY.json) retains the exact client, full source and machine relations, all application frames, and previous failures. General float-gamma closed-form equivalence, Tensor LRs, fractional epochs and arbitrary-size Python integers remain open.

**RReLU public interface.** The [new native candidate](tools/current_runtime/public_rrelu_f32_v1/README_NATIVE_V2.md) passes **18/18 cases and all 52 stages**, including output and gradient bits, complete RNG states, public gradient-node names and single-parent edges, module representation, scalar/empty/view cases, train/eval and no-grad behavior. All 2,963 frames succeed. The native class-52 mapping and module-line correction resolve the baseline metadata failures; the numerical and RNG kernels are unchanged. Independent read-only review associates all 52 actual object audits to their stages and explains the inherited post-synchronization transport counters. All 171 original v2 files and the separate whole-capsule restore are retained.

**Cat and Stack public interfaces.** The new functional exports and native class-50/51 mappings match all **32 fixed-reference cases / 94 stages** numerically and all 30 gradient-node names. The original new-image checker remains failed because it treated post-synchronization counters as actual audit-frame positions. The [independent full-stream review](tools/current_runtime/public_cat_stack_f32_v1/INSTALL_LEDGER_NATIVE32_SUPPLEMENT_v2.json) passes all 5,722 original frames and exactly associates all 94 successful audits; original reports remain unchanged. The [variable-parent source delivery](tools/current_runtime/public_cat_stack_variable_parents_v1/COMPLETE_DELIVERY.json) preserves the failed 99e64d3b application and publishes the d690c378 correction: map the tagged logical parent-record address before physical bounds checks. The [new application](tools/current_runtime/public_cat_stack_variable_parents_v1/address-fix/native91824/COMPLETE_DELIVERY.json) now passes **16/16 cases and all 46 stages**: 9,600 complete frame pairs, 46 successful audits and 136 ordered parent-edge queries, including 22 `None` edges. Repeated parents, empty inputs, mixed gradient requirements and views retain their observed Torch behavior. The original failed execution remains recorded.

[Checkpoint 245](reports/checkpoint245-root-review/ROOT_REVIEW.json) publishes these results and the compact compiler's complete paired instruction, function and linked-image records. The latter include 342,949,551 decoded instruction-record bytes, 32,779,487 bytes of function relations and 20,316,021 bytes of linked-image relations; independent restoration checks the entire archive and gzip stream. These candidates are being combined for an integrated application build. The default installation above remains the qualified e157 release.

**Additional scheduler coverage.** Eight fixed-reference StepLR cases add 81 observations for floating gamma, multiple groups and explicit epochs. All numerical values, types and states match. The original native checker result remains failed; an independent review passes all 2,206 original frames after identifying commands by both frame and command index. The [delivery](tools/current_runtime/optimizer_scheduler_v1/V7_FLOAT_GAMMA_MULTIGROUP_DELIVERY.json) includes both results. A separate [whole-body archive](tools/current_runtime/optimizer_scheduler_v1/COMPLETE_THREE_NATIVE_CUSTODY_DELIVERY.json) now retains all 931 original native-build files across the three StepLR versions, with a complete independent inverse check.

**ExponentialLR.** The new public scheduler passes **12/12 cases and 105 stages**, including resume initialization, direct `get_lr`, multiple groups, signed coefficients, integer learning-rate behavior and state restoration. The application uses 184 native scheduler commands, 38 SGD updates and 105 successful audits over 3,025 complete frame pairs. LR arithmetic executes in HIA. The client correction preserves supplied `initial_lr` key order; existing StepLR bodies and the v6 HIA image remain unchanged. The [complete delivery](tools/current_runtime/optimizer_scheduler_v1/EXPONENTIAL_LR_V1_COMPLETE_DELIVERY.json) preserves the earlier 10/12 failure and the corrected execution.

**New formal compiler run.** [Checkpoint 246](reports/checkpoint246-root-review/ROOT_REVIEW.json) installs one independent push-triggered workflow for the compact compiler's complete original bootstrap, fresh native build, machine inspection and paired comparison. Local preflight passes, and all 197 existing input paths match current `main`. The workflow keeps the original 4 GiB / 600 second service bounds and all 14 native limits. Its actual hosted result will be recorded separately after execution.

**Integrated image and complete records.** [Checkpoint 247](reports/checkpoint247-root-review/ROOT_REVIEW.json) retains all **607 original files / 136,687,314 bytes** for the combined 6a423d87 image. This image passes its fresh 65-process native build, complete machine inspection, RReLU 18/52 and StepLR 6/47. Its graph-address successor is tracked separately.

**Recovery of the successor.** The 4f86c8f1 successor completed source, native, machine and component checks, but the execution environment reset its temporary directory before the full original files were archived. The [record of retained and missing artifacts](reports/checkpoint247-root-review/INTEGRATED4F86_CUSTODY_BOUNDARY.json) preserves the original executor receipts. A new persistent recovery build and new application records are required. The training reference exited with signal 9 before its final report; its cause remains unknown and it does not qualify the complete training cohort.

**LinearLR and the combined source.** [Checkpoint 248](reports/checkpoint248-root-review/ROOT_REVIEW.json) adds 20 private HIA functions for LinearLR and preserves the existing scheduler bodies. Its standalone source/native/machine checks and 122 scalar component cases pass. The [complete core delivery](tools/current_runtime/optimizer_scheduler_v1/linear-lr-v1/CORE_DELIVERY.json) contains the original source, client, component results and machine proof. The new [combined source](tools/current_runtime/integrated42cc3d30_source_v1/COMPLETE_DELIVERY.json) integrates this implementation with RReLU and the corrected variable-parent graph: **4,668 functions, 45,286 blocks and 214,997 instructions across 64 units**. Its application qualification is tracked separately.

**Compiler CI preparation repair.** The first compact-compiler hosted run stopped while preparing bootstrap paths, before any bootstrap/native/machine/paired execution. [The original failure](tools/current_runtime/frame_disp8_ci53230079614_failure_v1/FAILURE_CORE_DELIVERY.json) is retained. A [separate v2 workflow](tools/current_runtime/frame_disp8_e157_formal_ci_v2/COMPLETE_DELIVERY.json) creates six exact canonical input files and executes the original bootstrap runner unchanged. Its complete 217-file preflight passes; the hosted result remains pending at this checkpoint.

**Stable reference inputs.** A [complete readback-checked local copy](tools/current_runtime/fixed_torch215_localization_v1/INSTALL_LEDGER.json) preserves all 15,400 fixed Torch site files and 794,430,212 bytes, with new physical identities recorded explicitly. Application limits remain 90 CPU / 120 worker-wall / 150 outer seconds and 2 GiB. The [d690 complete native archive](tools/current_runtime/public_cat_stack_parents_d690c378_native65_machine64_v1/COMPLETE_DELIVERY.json) now preserves the full source, all native products and the machine proof behind the previously published variable-parent application result.

**LinearLR and MultiStepLR application checks.** [Checkpoint 249](reports/checkpoint249-root-review/ROOT_REVIEW.json) publishes LinearLR **24 cases / 166 stages** and MultiStepLR **24 cases / 204 stages**, with type-sensitive learning rates, optimizer state and scheduler state matching the fixed PyTorch reference. Their numerical updates execute in native HIA. The [LinearLR delivery](tools/current_runtime/optimizer_scheduler_v1/linear-lr-v1/PUBLIC24_DELIVERY.json) preserves the complete original streams. The [MultiStepLR delivery](tools/current_runtime/optimizer_scheduler_v1/multi-step-lr-v1/CORE_DELIVERY.json) preserves its full original reports and controls and explicitly records the raw stream files lost in an environment reset; those original executions have not been replayed.

**Microbatch gradients and combined training.** The [cat/stack microbatch delivery](tools/current_runtime/public_cat_stack_microbatch4_v1/INSTALL_LEDGER.json) passes **4 cases / 36 stages**, including two-backward gradient accumulation, clearing gradients to `None`, a third fresh backward, repeated parents and retained graph metadata. The combined 42cc3d30 image passes its [fresh 65-process build and complete 64-unit machine check](tools/current_runtime/integrated42cc3d30_native65_v1/COMPLETE_DELIVERY.json). Its [original training run](tools/current_runtime/integrated42cc3d30_training4_original_v1/COMPLETE_DELIVERY.json) completes all **4 cases / 52 stages** but remains **FAIL**: four loss values differ from the reference by one F32 ULP. The complete original training streams and a separate read-only wire review are retained. This combined training cohort is not qualified.

**F32 sum ordering and combined training.** [Checkpoint 250](reports/checkpoint250-root-review/ROOT_REVIEW.json) fixes the four one-ULP training loss differences by routing dense F32 sums of at least eight elements and rank at most four through the existing tail-first eight-lane reduction. The [source change](tools/current_runtime/public_f32_sum_dense_avx2_v1/INSTALL_LEDGER.json) modifies one HIA function, adding four blocks and nine instructions. All other 4,667 function bodies and all ABI headers remain byte-identical. The new **e5b9115d** source passes its complete source check and [fresh native build and 64-unit machine inspection](tools/current_runtime/integratede5b9115d_native65_machine64_v1/COMPLETE_DELIVERY.json).

The [new combined training run](tools/current_runtime/integratede5b9115d_training4_v1/INSTALL_LEDGER.json) passes **4 cases / 52 stages**, with **22,106 wire frames, 48 scheduler commands and 52 successful public audits**. Every recorded loss, parameter, gradient, RNG state, optimizer state, scheduler state and graph observation matches the fixed PyTorch reference. All four original loss differences are resolved. The complete 68 original training files and 204 original native build files are preserved. The original 42cc3d30 training failure remains available under its original execution identity.

**MultiStepLR on the combined image.** [Checkpoint 251](reports/checkpoint251-root-review/ROOT_REVIEW.json) adds a [new complete MultiStepLR run](tools/current_runtime/integratede5b9115d_multistep24_v1/INSTALL_LEDGER.json) on the e5b9115d / f7c09dba image: **24 cases, 204 stages, 347 native scheduler commands and 87 SGD updates** all match the fixed reference. All 174 actual output files are preserved in a complete 241-file archive with the client and controls. The 16-file client adds MultiStepLR while retaining the other client files and existing scheduler implementations.

**ConstantLR native core.** The [ConstantLR core](tools/current_runtime/optimizer_scheduler_v1/constant-lr-v1/CORE_DELIVERY.json) extends three existing HIA functions without adding declarations. Its complete source check, fresh 65-process native build and 64-unit machine inspection pass. All **254 scalar component cases**, including the 122 existing LinearLR cases and 132 ConstantLR cases, pass against their scalar reference. Its public application delivery is recorded separately.

**Compiler CI final join repair.** The [original v2 hosted run](tools/current_runtime/frame_disp8_ci53235896912_failure_v1/FAILURE_CORE_DELIVERY.json) passed source, bootstrap, native, machine and paired stages, then failed at the final header-role assertion. A [complete read-only review](tools/current_runtime/frame_disp8_ci53235896912_failure_v1/header-join-repair-v1/COMPLETE_DELIVERY.json) verifies all 987 original files and joins the actual MACHINE HIA execution record with the unchanged paired header proof. The original run remains failed. The [new v3 workflow](tools/current_runtime/frame_disp8_e157_formal_ci_v3/COMPLETE_DELIVERY.json) uses the corrected join, preserves all stage algorithms and resource bounds, and has passed the complete 218-input preflight. The first failed hosted run now also has its [complete 543-member original artifact](tools/current_runtime/frame_disp8_ci53230079614_failure_v1/COMPLETE_ARTIFACT_DELIVERY.json) available.

**ConstantLR public execution.** [Checkpoint 252](reports/checkpoint252-root-review/ROOT_REVIEW.json) publishes [24 ConstantLR cases and 183 stages](tools/current_runtime/optimizer_scheduler_v1/constant-lr-v1/PUBLIC24_DELIVERY.json) against the fixed PyTorch reference. All type-sensitive scheduler and optimizer observations match, including **314 native scheduler commands, 83 SGD updates and 5,747 wire frames**. A separate complete read-only review checks all stages and frames; the complete 293-member archive preserves the original controls and application streams.

**ConstantLR in the combined source.** The [b7b7e8eb source and client](tools/current_runtime/optimizer_scheduler_v1/constant-lr-v1/d5-composition-v1/DELIVERY.json) combine the existing e5b9115d runtime with ConstantLR by replacing three existing HIA bodies and the scheduler client module. The other 4,665 HIA bodies and the other 15 client files remain unchanged. Its independent [complete 113-file source gate](reports/checkpoint252-root-review/b7-original-source-gate/source-check-v1/REPORT.json) passes under the original 10 CPU / 15 worker-wall seconds and 256 MiB limits: **4,668 functions, 45,304 blocks, 215,077 instructions and 64 units**. The complete source archive and restoration controls are published. Native and application qualification of this combined candidate are tracked separately.

**Formal compiler CI passed.** The [original v3 hosted run](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/53240657605) on commit `7f73f94e8989ed081ece885e02e396116608bbe8` completed successfully, including source, 17 bootstrap processes, 65 native build processes, all 64 machine units, 128 paired objects, the final header join and artifact upload. [Original run, job and artifact API records](reports/checkpoint252-root-review/formal-v3/) are preserved. Complete artifact reader custody is a separate delivery; the earlier failed runs retain their original results.

**Sum and mean boundary checks.** [Checkpoint 253](reports/checkpoint253-root-review/ROOT_REVIEW.json) preserves the [original 36-case / 108-stage cohort](tools/current_runtime/integratede5b9115d_sum_boundaries36_v1/INSTALL_LEDGER.json): **34 cases pass and two fail**. Dense inputs around 8,192 elements pass. The failures isolate a broadcast F32 sum ordering difference and the initial mean gradient version. All six original execution reports, terminals, case outputs and request/response streams have been recovered from the preserved ZIP prefix and checked against the complete reports; the missing original archive suffix is recorded explicitly.

**Mean gradient ownership repair.** The [HIA source repair](tools/current_runtime/f32_mean_initial_gradient_version_v1/DELIVERY.json) adds mean's kind `63324` to the existing owned-contribution decision in `expm1_previous_incoming_describe`. Three instructions are added, with no new blocks or calls. The other 4,667 complete function bodies, the numerical mean backward implementation and the general version accumulator remain unchanged. Its original bounded source check passes. A separate read-only audit retains all 98 frames of the original failed case; execution of the repaired unified image is tracked in its own delivery.

**Combined sum, mean and ConstantLR runtime.** [Checkpoint 254](reports/checkpoint254-root-review/ROOT_REVIEW.json) publishes the complete **240d4341** source: **4,671 HIA functions, 45,335 blocks, 215,204 instructions and 64 units**. The [combined source](tools/current_runtime/f32_mean_initial_gradient_version_v1/composition-v1/DELIVERY.json) adds three private helpers for row-wise F32 broadcast reduction and repairs mean's initial gradient ownership decision. The [fresh 65-process build and 64-unit machine inspection](tools/current_runtime/integrated240d4341_native65_machine64_v1/COMPLETE_DELIVERY.json) pass with a **16,384,000-byte executable**, 27,476 imported calls and 471,744 bytes of required stack. All 204 original build files are preserved.

**Both concrete failures are resolved on that image.** The [new 36-case / 108-stage cohort](tools/current_runtime/integrated240d4341_sum_boundaries36_v1/INSTALL_LEDGER.json) passes every recorded value, type, metadata and backward comparison, including the broadcast sum, mean gradient version and 8,191/8,192/8,193-element boundaries. All 3,572 frames and 108 public audits are preserved in complete archives. The [new ConstantLR run](tools/current_runtime/f32_mean_initial_gradient_version_v1/composition-v1/constant24-v1/DELIVERY.json) passes **24 cases / 183 stages**, with 314 native scheduler commands and 83 SGD updates on the same image and unified client. The original failed executions retain their results.

**Complete formal compiler result.** The [v3 success delivery](tools/current_runtime/frame_disp8_e157_formal_ci_v3/original-success-v1/COMPLETE_CORE_DELIVERY.json) verifies all **988 original artifact members**, 17 bootstrap and 65 build processes, 64 machine units, 128 paired objects and all 2,644,487 paired-proof lines. Its independent join matches every original final-report field and the four real bounded services. This qualifies the recorded e157 compiler experiment; hosted verification of the new 240d runtime is tracked separately.

**Hosted verification of the new combined runtime.** The [240d formal workflow](tools/current_runtime/integrated240d4341_formal_ci_v1/COMPLETE_DELIVERY.json) restores its complete source and toolchain from the same checkout. All **116 delivery files and 54 declared execution inputs** have complete root readback. It starts once on this trigger's main-branch push, builds 64 objects and one executable under the original 600-second / 4 GiB service limit, then runs the complete 64-unit machine inspection in a separate bounded service. Its result is pending at this checkpoint; the expected executable is `dc7da3f55fe58a7ce9512760f89ce2d5bc2e5426822659d5fe13f6cb2f94e9c4`.


## Full rewrite acceptance

Full-target counters remain **0/2,590 completely qualified schemas, 0/688 completely qualified derivative declarations and 0/17 completely qualified subsystems**. Each counter requires its complete contract to pass; these counters are distinct from implemented HIA functions and passing finite cohorts.

Remaining contracts cover ABI and storage lifetime; all dtypes and layouts; native schemas, views and mutation; differentiation and frontend dispatch; neural networks, optimizers and schedules; randomness and serialization; accelerators and distributed execution; compilation/export and data pipelines; platforms and final integration.

The [full acceptance contract](compatibility/full-acceptance.json) contains the exact 17 gates and frozen PyTorch source identity. Original failures, incomplete qualifications and executions with unknown termination remain recorded under their original identities.

**Unified training on 240d.** [Checkpoint 255](reports/checkpoint255-root-review/ROOT_REVIEW.json) publishes the [four complete training cases](tools/current_runtime/f32_mean_initial_gradient_version_v1/composition-v1/training4-v1/COMPLETE_DELIVERY.json): **52 stages, 12 backward passes, 48 scheduler commands and 22,106 frames**, all matching the original fixed reference in numerical values, types and metadata. The same 240d image and unified client16 execute repeated parents, cat/stack, transposes and empty tensors through the recorded training lifecycle. All original execution files and the complete archive have independent byte and observation readback. [The exact-source hosted run](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/53245903493) started automatically from checkpoint 254; its final result is tracked separately.

**Self-contained 240d offline package.** [Checkpoint 256](reports/checkpoint256-root-review/ROOT_REVIEW.json) publishes the [complete candidate installer](tools/current_runtime/current240d4341_unified_runtime_release_v1/COMPLETE_DELIVERY.json). Its 48 transport parts reconstruct **132 files / 51,100,399 bytes**: the complete 113-file HIA source package, unified client16, exact native executable, license and notice. Actual offline installation verifies every member's full content, compression EOF and mode. Two native SGD sessions using the installed binary and client pass for F32 and BF16, including all 64 frames.

```sh
python3 -I -S -B runtime/current240d4341_unified_runtime_release_v1/INSTALL.py --output "$PWD/.heptatorch-240d"
python3 -I -S -B runtime/current240d4341_unified_runtime_release_v1/ENTRY.py --package "$PWD/.heptatorch-240d/package" check
```

[The exact-source formal run](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/53245903493) completed successfully in all 16 steps. Complete artifact admission and the remaining same-image application deliveries are tracked before promoting this candidate to the default release.

**Optimizer regressions on the unified 240d image.** [Checkpoint 257](reports/checkpoint257-root-review/ROOT_REVIEW.json) publishes [all five complete cohorts](tools/current_runtime/integrated240d4341_optimizer_regressions_v1/INSTALL_LEDGER.json). They pass **84 cases / 716 stages**, **60,810 complete frames** and **876 successful public audits** on the exact 240d native image and client16, with every original reference, observer and comparison retained. All 1,182 original files / 111,437,636 bytes are preserved by 83 transport parts and a complete independent restoration.

| 240d cohort | Cases | Stages | Frames | Public audits |
| --- | ---: | ---: | ---: | ---: |
| Half/BFloat16 Adam and AdamW | 12 | 108 | 8,568 | 108 |
| High-rank layout Adam and AdamW | 12 | 108 | 9,540 | 108 |
| RMSprop | 20 | 180 | 14,338 | 180 |
| Adagrad | 20 | 180 | 13,548 | 180 |
| Low-precision SGD | 20 | 140 | 14,816 | 300 |

**MultiStepLR and LinearLR on 240d.** [Checkpoint 258](reports/checkpoint258-root-review/ROOT_REVIEW.json) publishes the [two complete application cohorts](tools/current_runtime/f32_mean_initial_gradient_version_v1/composition-v1/schedulers3-v1/COMPLETE_DELIVERY.json): **24 MultiStepLR cases / 204 stages** and **24 LinearLR cases / 166 stages**. They execute **631 native scheduler commands and 156 SGD updates**, with all **10,490 frames** and **370 public audits** retained. Both original native executions pass under the unchanged limits. The complete original archives, original numerical observations and separate readback records are published; ExponentialLR, RReLU and the remaining StepLR release checks retain their separate pending state.

**Reproducible continuation from the published package.** [Checkpoint 259](reports/checkpoint259-root-review/ROOT_REVIEW.json) records [complete recovery from the immutable release and native archives](tools/current_runtime/integrated240d4341_recovery_v1/COMPLETE_DELIVERY.json). It restores all **132 release files and 204 native-build originals**, passes the original complete source gate, and checks **348 current inputs and 64 objects** before subsequent application work. The restored image and client are byte-identical to the published 240d package. Original process identities and completed test results retain their original records.

**Complete hosted qualification of the 240d build.** [Checkpoint 260](reports/checkpoint260-root-review/ROOT_REVIEW.json) publishes the [complete original hosted run](tools/current_runtime/integrated240d4341_formal_ci_v1/actual-run53245903493-v1/COMPLETE_DELIVERY.json): [run 53245903493](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/53245903493) succeeds on all 16 steps. Its fresh 64-object build and link produce the exact **16,384,000-byte dc7da3f5 image**, and the complete machine check joins **27,476 imported calls** with **471,744 required stack bytes**. The native and machine services peak at **327,835,648** and **299,405,312 bytes** respectively under the original 4 GiB cgroup bound. All **397 artifact members / 130,480,266 decoded bytes**, 65 original tool terminals, full original job log and independent readback are preserved by 125 transport parts. This qualifies the frozen build and machine checks; the default release and full PyTorch acceptance remain separate.

**Open repeated-dimension F32 sum gap.** [Checkpoint 261](reports/checkpoint261-root-review/ROOT_REVIEW.json) preserves a [new fixed 24-case rank-3/rank-4 baseline](tools/current_runtime/f32_sum_repeatdims_baseline24_v1/INSTALL_LEDGER.json). All 24 cases complete forward and backward under the original limits; **13 match and 11 differ**, with 44 output-bit comparisons differing across the forward/backward observations. Every other compared field, including gradients, matches. For example, shape `(2, 3, 8)`, strides `(0, 0, 1)`, and offset 2 yields 1.0 on the current image versus 6.0 in the fixed reference. The complete reports and terminal records are preserved. The original raw-stream archive was captured before the executor disconnected, and **11 of 19 transport parts** reached Git; the remaining eight are explicitly unconfirmed. The 240d candidate remains experimental while this numerical gap is repaired and checked against the same reference.

**Remaining frozen-image scheduler and RReLU regressions.** [Checkpoint 262](reports/checkpoint262-root-review/ROOT_REVIEW.json) publishes [four complete native application cohorts](tools/current_runtime/f32_mean_initial_gradient_version_v1/composition-v1/recovered-applications-v1/COMPLETE_DELIVERY.json): ExponentialLR **12 cases / 105 stages**, RReLU **18 / 52**, StepLR **6 / 47**, and floating-gamma/multiple-parameter-group StepLR **8 / 81**. All **44 cases / 285 stages** pass against the fixed references. Their **9,265 frames**, **460 native scheduler commands**, **66 SGD updates** and **16 RReLU backwards** are preserved in four complete archives containing **498 members / 32,114,353 bytes**. Each archive has an independent complete byte, stage and wire readback. Earlier preparation failures are preserved separately. The rank-3/rank-4 sum gap recorded in checkpoint 261 remains open.

**HIA short-branch compiler successor.** [Checkpoint 263](reports/checkpoint263-root-review/ROOT_REVIEW.json) publishes an [independent compiler source candidate](tools/current_runtime/rel8_branch_compiler_v1/source-stage-v1/COMPLETE_DELIVERY.json) that selects short x86-64 branches after layout relaxation. It preserves all **128 original function interfaces** and **121 unchanged function bodies**, with seven modified bodies and six new helpers. The complete HIA lowering and original two-unit source checks pass: **134 functions / 1,702 blocks / 8,753 instructions**, split into units of 5,918 and 2,835 instructions. The existing 2 MiB workspace and all 14 caps are retained. The finite source checker passes **124 layout and displacement-boundary cases** and rejects ten substantive mutants. Native bootstrap and whole machine correspondence are the next qualification steps; the installed compiler remains unchanged.

**HIA repeated-dimension sum repair and native compiler bootstrap.** [Checkpoint 264](reports/checkpoint264-root-review/ROOT_REVIEW.json) publishes the [new HIA rank-3/rank-4 sum implementation](tools/current_runtime/f32_sum_repeat_rank34_source_v1/INSTALL_LEDGER.json), adding eleven private helpers while preserving the old rank-2 computation. The new runtime completes all 64 compilation units and linking, and complete machine checks decode **27,493 imported calls**. The [original rank-3 cohort](tools/current_runtime/f32_sum_repeat_rank34_ccbe_application_v1/INSTALL_LEDGER.json) now passes **12 cases / 36 stages with zero differences**, repairing its six earlier failing cases; the root independently compares all complete observations with the frozen Torch reference. Rank-4 and the earlier 36-case regression remain pending. A subsequent executor reset removed the new native archive before its 85 parts were uploaded, and removed the rank-3 raw wire files; complete source, control, report and terminal records are preserved and the missing transport is explicit. Separately, the [HIA short-branch compiler bootstrap](tools/current_runtime/rel8_branch_compiler_v1/bootstrap-v1/COMPLETE_DELIVERY.json) completes **17 native steps** with **byte-identical first and second generations**. The earlier sum baseline's [preserved ZIP prefix](tools/current_runtime/f32_sum_repeatdims_prefix_recovery_v1/INSTALL_LEDGER.json) now independently recovers all **214 original execution files** from its four cohorts without replaying them; the original ZIP tail remains absent.

**Rank-3/rank-4 sum repair qualified on both original cohorts.** [Checkpoint 265](reports/checkpoint265-root-review/ROOT_REVIEW.json) completes the [rank-4 cohort](tools/current_runtime/f32_sum_repeat_rank4_persistent_v2/INSTALL_LEDGER.json): **12 cases / 36 stages, zero differences**. Together with the already completed rank-3 cohort, all **24 original cases** now match, including the 11 cases that failed before the HIA repair. The [original 36-case regression](tools/current_runtime/f32_sum_ccbe_original36_regression_v1/INSTALL_LEDGER.json) also passes **108 stages / 3,572 frames / 108 public audits** with zero differences. Root independently compares every complete specification and observation from the new 48 cases with the frozen references using exact Python types. All 498 new original execution files and all 20 archive parts are preserved.

The [new durable ccbe build](tools/current_runtime/integratedccbe2dd1_durable_native65_v1/COMPLETE_DELIVERY.json) compiles all 64 units and links a byte-identical **16,416,768-byte executable**. Its complete image transport and full 64-object machine proof are published; all 27,493 imported calls and the original 471,744-byte stack requirement pass. The source constructor's separate 10.000981-second CPU failure is preserved, while the independent complete 113-file source check passes under its original limit. The earlier rank-3 raw-stream gap and earlier native-archive gap remain explicit. The default release and full-target acceptance counters are unchanged.
