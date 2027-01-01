# HeptaTorch

HeptaTorch develops a PyTorch-compatible runtime in HIA. Its numerical kernels compile to a native Linux x86-64 executable; a Python client supplies the public transport interface. The current release contains **4,540 HIA functions across 64 units**. The full PyTorch rewrite is in progress.

## Latest source increment

[Checkpoint 233](reports/checkpoint233-root-review/ROOT_REVIEW.json) fixes high-rank low-precision Adam plan generation in HIA. A dedicated planner clone uses the admitted rankN private-state validator, and the scalar67 step loop calls that clone. The original planner, other callers and63 other units remain unchanged. The **4,627-function** source passes complete restoration, fresh native64+link and MACHINE64 inspection. All **12 original cases /108 lifecycle stages now pass**, closing the four first-step failures recorded earlier.

The new rank5/17/64 layout cohort passes8 cases and exposes4 further failures for transposed parameter states: state publication succeeds, then physical dtype metadata query96/mode6 returns status9 before the update. All8 passing cases complete their nine stages, including gaps, broadcast gradients, empty tensors and vector tails. This distinct metadata path is the next active repair.

[Checkpoint 232](reports/checkpoint232-root-review/ROOT_REVIEW.json) merges the high-rank low-precision implementation with the held-release repair into a complete **4,626-function /64-unit** source package. All113 files restore exactly and the original source gate passes; unit04 and unit18 remain at256 declarations. It also retains the complete original Adagrad20 execution, all90 original files from the failing low-precision cohort and all67 original composed-runtime CI result files.

The completed composed-runtime CI is now bound to its exact **16,560,128-byte** image and whole machine proof. Its native and machine stages stayed within their actual4GiB service cgroups, with peaks of327,995,392 and298,455,040 bytes. The overall log-print timeout remains recorded. The separate low-precision planner repair is undergoing its own new native build and application checks.

[Checkpoint 231](reports/checkpoint231-root-review/ROOT_REVIEW.json) adds the complete **4,626-function high-rank low-precision Adam/AdamW source**, its exact client change and independently restored full source relation. Its actual local native build compiles all64 units and links a **16,650,240-byte** image. Independent MACHINE readback checks all64 objects and **27,227 imported calls** under the unchanged compiler/linker limits.

The same image passes **20 Adagrad cases /180 fixed-reference lifecycle stages**, including public state and ordinary cleanup. The existing low-precision Adam cohort exposes a remaining defect: **8 cases pass completely; 4 rank5 cases return status9 on their first update**. A scoped plan-generation repair is in progress. The newly fixed rank5/17/64 layout reference passes **12 cases /108 stages** in PyTorch; its HIA execution is pending that repair.

The composed held-release repair also passes the complete original source gate. Moving one unchanged helper to its sole caller's unit keeps both affected units at the original **256-declaration limit**. Its merged native application remains a separate qualification step.

The [complete composed-source CI run](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/53202693692) has successful native65, MACHINE64 and final-join stages. The overall workflow failed while printing the complete log within its one-minute step limit. Root has read the complete **926-member artifact** and all67 log-carried files; the historical failure is retained and log transport is being repaired for future runs.

The installed release below remains **8b83e0a1**. Full PyTorch qualification is still **0/2,590 schemas, 0/688 derivatives and 0/17 complete subsystems**.

## Install and run the current release

The **8b83e0a1 + MOV32 + F64 rank64 Adam/AdamW + repeated-parameter SGD** bundle contains the complete HIA source package, validated client and native image. Installation requires Python 3 on Linux x86-64 and reads the checked-in files without a network request.

```sh
python3 -I -S -B runtime/current8b83_mov32_f64_rank64_sgd_duplicates_release_v1/INSTALL.py --output "$PWD/.heptatorch-8b83"
python3 -I -S -B runtime/current8b83_mov32_f64_rank64_sgd_duplicates_release_v1/ENTRY.py --package "$PWD/.heptatorch-8b83/package" check
python3 -I -S -B tools/current_runtime/current8b83_mov32_f64_rank64_sgd_duplicates_release_v1/CHECK_INSTALL.py --installed "$PWD/.heptatorch-8b83" --entry "$PWD/runtime/current8b83_mov32_f64_rank64_sgd_duplicates_release_v1/ENTRY.py" --output "$PWD/.heptatorch-8b83-smoke"
```

Use new output directories. The installer verifies all **130 files /50,392,025 payload bytes**. The final command checks the installed source and runs actual F32 and BF16 SGD updates through the installed executable. The [installation guide](tools/current_runtime/current8b83_mov32_f64_rank64_sgd_duplicates_release_v1/README.md) describes the complete47-part archive and its checks. [Checkpoint217](reports/checkpoint217-root-review/ROOT_REVIEW.json) records the new installed executions and the complete135-file delivery.

The [machine-readable release identity](runtime/current-release.json) fixes the exact source,image,client,installation and verification scope. The canonical runtime directory references the same50 Git bodies as the original release delivery.

A small F32 example uses the installed client:

```python
from pathlib import Path
import struct
import sys

installed = Path(".heptatorch-8b83").resolve()
sys.path.insert(0, str(installed / "client"))
import heptatorch as h

with h.TensorSession(installed / "bin/heptatorch") as session:
    shape = (1, 2, 1, 1, 1)
    parameter = session.from_bytes(struct.pack("<2f", 1.0, 2.0), shape,
                                   dtype=h.float32, requires_grad=True)
    gradient = session.from_bytes(struct.pack("<2f", 0.5, -0.25), shape,
                                  dtype=h.float32)
    parameter.grad = gradient
    optimizer = h.optim.SGD([parameter], lr=0.25, momentum=0.5,
                            weight_decay=0.25, maximize=True)
    optimizer.step()
    print(struct.unpack("<2f", parameter.to_bytes()))  # (1.0625, 1.8125)
```

## Verified behavior of the current release

| Area | Actual result and exact scope |
| --- | --- |
| HIA source | 4,540 functions,44,506 blocks and210,363 instructions across64 units; complete113-file source gate and portable reconstruction pass |
| Native executable | 64 fresh compilations and one link produce16,445,440 bytes, SHA256 `663807752024027e9f3cb9f08348e58b8fc5d70fdc2117415324e06ffb5b5057`;331,776 bytes below the original16MiB cap |
| Independent machine readback | All64 objects and26,770 imported calls pass;470,272-byte required stack; complete 4,107,373-byte formal-CI proof retained |
| F64 Adam and AdamW | The exact release source,image and client pass20 fixed rank5/17/64 cases,180 lifecycle stages,15,027 frame pairs,60 native updates and180 public53 observations |
| F32/F64 repeated Adam and AdamW | The exact current source/image/client pass 8 cases, 72 stages, 6,884 frame pairs, 24 native step commands and 72 public53 observations against the fixed Torch reference |
| Newly installed F32/F64 SGD | All48 original unique-parameter cases pass the independent dyadic oracle;5,640 frame pairs and88 version4 updates |
| Newly installed smoke | Both F32/BF16 rank5 cases and all64 frame pairs pass |
| Complete installation | All130 files /50,392,025 bytes restored and verified without network access |

The installed48 run uses15.467181 child CPU seconds and17.534826 wall seconds. The smoke uses2.631244 child CPU seconds and2.648390 wall seconds. Both retain the original90 CPU /120 alarm /150 outer seconds and2GiB limits,exit0,complete stdout/stderr EOF and all owned processes gone.

The F64 application result is the separately executed native20 session45596, whose source,image and client bytes equal this release. Its complete record is [retained here](tools/current_runtime/adam_rankn_frontier_v1/f64_rank64_native20_v1/README.md); it was not rerun as an installed20 cohort. The release's complete417-member I/O archive retains both new installation checks,all source relations and original preparation failures.

## Optimizer state and repeated parameters

Native F64 Adam/AdamW state now covers ranks0–64. The step scalar is F32 and the moment tensors match the parameter dtype. The earlier low-rank increment passes24 cases /216 stages,including20 F64 cases and4 F32 controls. The rank5–64 successor has its own complete source,native build,machine proof and20-case lifecycle result. Both include views,AMSGrad,empty tensors and checkpoint restoration within their fixed cohorts. [Checkpoint213](reports/checkpoint213-root-review/ROOT_REVIEW.json) and [Checkpoint214](reports/checkpoint214-root-review/ROOT_REVIEW.json) retain the exact incremental HIA changes and original executions.

The installed SGD client retains same-group repeated parameters,upstream warning behavior,ordered updates,shared momentum state and last-occurrence checkpoint numbering. Sharing a parameter across different groups remains rejected. The original26-case /261-stage reference comparison uses the preceding0193559b image and its exact client. [The original source changes and cohort](tools/current_runtime/sgd_duplicate_parameters_v1/README.md) retain that qualification and its observed failures. The current8b83 bundle has separate installed smoke and unique48 checks above.

The current image and client now also pass the separate **repeated-parameter Adam/AdamW cohort: 8 cases, 72 stages and 6,884 frame pairs**. It covers F32/F64, AMSGrad on/off, ranks 5 and 64, two or three occurrences, and contiguous/transposed/gapped layouts. All 24 native optimizer-step commands and 72 public53 observations pass against the unchanged fixed Torch reference. [The complete original reference and native records](tools/current_runtime/adam_same_group_duplicates_v1/README.md) retain all 123 archive members and the exact finite scope.

Earlier F32 Adam28 and Half/BF16 SGD20 cohorts retain their original source/client/image bindings. The experimental Half/BF16 Adam implementation repairs a real unit26→unit24→unit22 import cycle and passes the complete 113-file/64-unit source gate at 4,576 functions. Its new fixed reference passes all 12 cases and 108 stages. [The source increment](tools/current_runtime/adam_lowprecision_admission_v1/SOURCE_CYCLE_REPAIR_AND_LAYOUT.v5.md) retains both original cycle failures. The experimental 4c985266 image passes all **8 inline lowprecision cases /72 stages**. Its separate 32-layout expansion records **18 complete passes and 14 Half NaN sign/payload failures**; all 580 recorded mismatches are retained. The public RMSprop bridge now has complete source/native/MACHINE records and a passing 20-case fixed reference; its first native20 cohort has **11 complete passes, 8 normal-close failures and 1 numerical failure**. [Checkpoint224](reports/checkpoint224-root-review/ROOT_REVIEW.json) preserves the actual code and every observed result. These experimental implementations remain separate from the installed 4,540-function default.

The next source repair changes only RMSprop's private denominator call to the existing F32 square-root provider. All **204 intermediate comparisons (34 elements ×6 fields)** match the frozen Torch values; the distinct complete-source read passes. The first atomic preparation timeout remains recorded. Half Adam's private NaN propagation repair reaches **4,580 functions** and passes **12,360 scalar checks**, including all 2,046 Half NaN encodings and seven source mutation controls. Independent machine readback covers all 64 objects and 26,961 imported calls. The new layout32 batch is incomplete after a supervisor exit-race and retains two observed AMSGrad/maximize numerical failures. [Checkpoint225](reports/checkpoint225-root-review/ROOT_REVIEW.json) records the complete source inverses, exact originals and the remaining native obligations.

The repaired Half/BFloat16 Adam v7 image now passes two distinct actual native cohorts: **8 cases /72 stages** and **32 layout cases /288 stages**, with **5,776 and23,104 complete frame pairs**, respectively. Root reads every complete case result and both original terminals, verifies the exact source/image bindings, exit0, both EOFs and completed cleanup. The 32-layout success closes the observed NaN-bit differences for that fixed cohort. The original v5/v6 failures remain preserved. Native F32 **Adagrad** also has a new public-state implementation with passing complete-source/client checks and a fixed **20-case /180-stage reference**; its own native application remains a separate gate. [Checkpoint226](reports/checkpoint226-root-review/ROOT_REVIEW.json) contains the actual results, complete prior build/application custody and the tested two-location supervisor exit-race repair.

The optimizer branches now have a single **4,588-function source candidate and composed14-file client**, with complete forward/inverse checks, an independent peer review, an18-part source archive and an actually successful restored source-entry check. [Restore instructions and exact scope](tools/current_runtime/composed_public_optimizers_v1/README.md) are included. Native Adagrad's first full build stopped at unit26; a separate four-function diagnostic identified duplicate SSA names in the new state-binding function. A complete local renaming repair is frozen for a new compilation identity. RMSprop's normal release failure is reproduced from an exact724-frame legal request prefix; its narrowly scoped held-reference repair awaits an observed terminal result. [Checkpoint227](reports/checkpoint227-root-review/ROOT_REVIEW.json) also preserves all401 original members of the successful Half Adam v7 source/VM/application delivery and the complete375-member earlier v6 native/MACHINE archive.

## Source, build and release records

[Checkpoint215](reports/checkpoint215-root-review/ROOT_REVIEW.json) retains complete F64 client and application records. The low-rank archive preserves861 original files;its original compression process exceeded its declared CPU limit,and that failure remains recorded. Independent byte restoration passed its original limits.

[Checkpoint216](reports/checkpoint216-root-review/ROOT_REVIEW.json) retains all324 original files /126,097,341 bytes for the newer8b83 native65 build,including113 source files,all64 objects,both tools and all116 input roles. It also retains all588 original files /192,385,639 decoded bytes and the complete log from the successful [exact38b5 formal run](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/53174234280),head`0cca47e6`,attempt1. That preceding formal CI identity remains separate from the new8b83 release. The [new exact8b83 four-stage workflow](.github/workflows/heptatorch-current8b83-mov32-f64-rank64-release-four-stage-once-v1.yml) has complete fixed inputs and a distinct once trigger. [Checkpoint219](reports/checkpoint219-root-review/ROOT_REVIEW.json) records its prepublication review. The [original run53180933313](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/53180933313) passed source and toolchain,then stopped before native compilation because two controller population bindings still used26768 instead of26770 imported calls. [Checkpoint220](reports/checkpoint220-root-review/ROOT_REVIEW.json) retains the actual failure and separately prepared repair. The [v2 workflow](.github/workflows/heptatorch-current8b83-mov32-f64-rank64-release-four-stage-once-v2.yml) repairs both exact counts and executes the original stages with all88 inputs. [Checkpoint221](reports/checkpoint221-root-review/ROOT_REVIEW.json) records complete root verification. The [new original run53183514932](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/53183514932) completed successfully through all four stages and the final full-image comparison. [Checkpoint222](reports/checkpoint222-root-review/ROOT_REVIEW.json) preserves the separate full failed-run ZIP and starts original source checks for the prepared Half/BFloat16 Adam implementation.

[Checkpoint223](reports/checkpoint223-root-review/ROOT_REVIEW.json) closes the successful run's complete original custody: all **588 archive members /192,518,097 expanded bytes**, the complete **35,467,589-byte ZIP**, every one of its 91 Git transport parts, all original stage reports, the **4,107,373-byte machine proof** and the final full-image comparison. The independent reader compares both complete 16,445,440-byte fresh and installed executables. [The original final report](tools/current_runtime/ci_artifact_git_custody_v1/actual53184912069/original-decoded/final/REPORT.json) passes. This readback executes no archived code and does not rerun the original CI.

The [earlier88f4 formal run](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/53158700951) and [compact compiler formal run](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/53162950886) retain their complete original archives in Checkpoints208–209. A separate reader compared all2,545,769 old/new instructions,65,894 MOV32 replacements,80,816 branches,51,823 direct calls and both complete images.

## Work toward the complete PyTorch target

Full default acceptance is **0/2,590 operator schemas,0/688 derivatives and0/17 complete subsystems**. These counters measure complete target contracts;they do not count finite cases or implemented HIA functions. The authoritative target remains [full-acceptance.json](compatibility/full-acceptance.json).

The F32 rank5–64 Adam second-step blocker and the F64 public-state rank64 blocker are repaired. The new native runtime and client now have a complete offline installation with passing regressions. Broader operator,dtype,layout and device behavior,automatic differentiation,accelerators,distributed execution,serialization,compiler export,data pipelines and final integration still require complete acceptance. Original source job11116 remains UNKNOWN.

[Continuation records](docs/continuation-plan.md) retain the checkpoint history. The [earlier README](docs/history/README-through-checkpoint198.md),[original release](runtime/current88f4_release_v1/README.md),[earlier compact release](runtime/current88f4_mov32_release_v1/README.md),[preceding compact38 release](runtime/current38b5_mov32_release_v1/README.md) and [preceding repeated-SGD release](tools/current_runtime/current38b5_mov32_sgd_duplicates_release_v1/README.md) retain their original records. License terms and upstream notices are in [LICENSE](LICENSE) and [NOTICE](NOTICE).
