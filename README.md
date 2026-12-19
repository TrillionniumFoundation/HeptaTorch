# HeptaTorch

HeptaTorch develops a HIA-native tensor, automatic differentiation and training runtime toward complete PyTorch compatibility. Tensor arithmetic, state updates, allocation and public command execution run in native HIA machine code. Python currently composes source, coordinates builds and drives independent validation.

The reproducible optimizer entry is **3811**, and **3815** adds genuine F64 leaf-view metadata and lifetime support. Current development candidates are **3825 / HTOPT067**, which handles actual floating-point step words, and **3822**, which adds F64 leaf-view differentiation and the corresponding audit repair. Their exact source, image and validation scopes are tracked in the [current implementation record](docs/runtime-progress.md). The [full acceptance ledger](compatibility/full-acceptance.json) remains **HOLD** for the complete upstream contract.

## Build and reproduce the optimizer candidate

On Linux x86-64 with Python 3.11 or newer, choose a new output directory:

```sh
make native3811-reproduce \
  HT3811_OUTPUT=/tmp/heptatorch3811-fresh \
  HT3811_BETA27=1
```

This command restores pinned inputs from committed archives, reconstructs the complete HIA source, builds two independent native images, verifies all 66 products, and runs the frozen public48, wide8, boundary88 and beta27 matrices. The [complete entry has passed all 11 phases](tests/optimizer_scalar66_powcompat3811_portable_v1/checkpoint-v1/complete-run-report.json) from a fresh directory. Reference observations are recovered from their original records; this command does not sample a new Torch reference.

The executable is written to `/tmp/heptatorch3811-fresh/work/build-v2/native-first/heptatorch`. It accepts the framed public tensor/optimizer protocol used by the included consumers. The [portable build guide](tools/current_runtime/optimizer_scalar66_powcompat3811_v1/README.md) documents explicit compiler, linker and reference overrides, complete bounds and expected outputs.

The historical `make`/`make test` targets retain the canonical800 full-gate procedure. Its source/image qualification is separately documented in [current-runtime.md](docs/current-runtime.md).

## Current results

| Source/image | Executed scope | Result |
| --- | --- | --- |
| 3811 | F32 and mixed parameter/default-step matrix: 48 cases, 384 cycles, 111,744 public field checks | Exact agreement |
| 3811 | Full binary64 optimizer options with F64 parameters: 8 cases, 64 cycles, 18,624 field checks | Exact agreement |
| 3811 | 88 boundary cases, 8,976 native frames and complete pure replay | All declared transaction checks pass |
| 3802 → 3811 | Near-one beta27 matrix: 16 cases, 37,248 exact field checks | 224 field differences → 0 |
| 3802 → 3811 | Public F64 step fill followed by a real update at step 3,845,639,951: 16 cases, 37,632 exact field checks | 187 field differences → 0 |
| 3815 | Genuine F64 leaf-view matrix: 8 cases, 21,728 checks of all 14 tensor fields | Exact agreement |
| 3815 | 164 Storage lifetime cases, 9,094 frames and 25,164 checks | Native execution and pure replay pass |
| 3815 | The unchanged public large-step matrix on the integrated image | 37,632 exact field checks, 0 differences |
| 3815 | Mixed48 genuine leaf views: 9,312 snapshots, all 130,368 original14 fields, 58,560 frames | Exact agreement |
| 3825 / HTOPT067 | F32 scalar-step rounding at 2^24 and 2^32 with real optimizer updates: 16 cases, 38,016 fields, 12,728 frames | Exact agreement; complete originals archived |
| 3822 | 42 F64 cases within the original84 clone/add/mul AD diagnostic | Finite backward/Saved-error paths, public audits and releases pass; fixed-Torch AD comparison in progress |

Every numerical result binds its own whole source, native image, public traffic and fixed reference. All compared floating-point words and signed zeros use the original exact policy. The beta27 and large-step failures remain available beside the successful successors. [Evidence and interpretation](docs/runtime-progress.md) lists the complete archives and the distinction between public field, lifetime and original whole-runtime qualification.

## Remaining work toward the full rewrite

The frozen inventory contains **2,590 native declarations, 688 derivative declarations and 17 complete subsystem contracts**. Finite matrices and HIA function counts measure implemented and tested scope; complete-declaration and subsystem closure require their full contracts.

Immediate work combines the new step-word and leaf-view AD implementations in one native image, runs the unchanged older protocol matrices, completes all fourteen-field AD comparisons, and bridges the original whole-runtime source and execution gates. Broader open work includes complete dtype/layout and alias semantics, higher-order/forward AD, module and optimizer state dictionaries, Python/C++ frontends, serialization, accelerators, distributed execution, compiler/export integration, data pipelines and platform packaging. The complete [blocker map](docs/runtime-progress.md#full-contract-blockers) retains all 17 gates.

The new optimizer results do not transfer the historical 35-suite qualification to their images. Canonical800 retains its own completed **35 groups / 16,365 cases**, plus the separate **1,124-case F64-view gate**. Each successor needs its own corresponding execution before that qualification can move.

## Source and evidence map

| Path | Contents |
| --- | --- |
| [3811 HIA source](runtime/torch_core/adam_scalar66_powcompat3811_v1/) | Whole source, exact derivation, arithmetic leaves and preserved inverses |
| [Platform power implementation](tools/current_runtime/optimizer_platform_power_v1/) | Native HIA log/exp/power implementation, upstream MIT attribution and complete qualification |
| [Portable optimizer entry](tools/current_runtime/optimizer_scalar66_powcompat3811_v1/) | Source recovery, paired build, original regression consumers and Make target |
| [3815 integration](tools/current_runtime/f64_leaf_view_joint3815_v2/) | Exact leaf-view delta, full source/build admission and fresh observed results |
| [Floating step-word implementation](tools/current_runtime/optimizer_scalar67_step64_v1/) | HTOPT067 HIA functions, complete source inverses and all original dual-build artifacts |
| [F32 step boundary result](tests/adam_f32_step_boundary_public16_v1/) | Exact 16-case result, complete fixed reference, public traffic and pure replay |
| [F64 leaf-view AD/audit implementation](tools/current_runtime/f64_leaf_view_ad3822_v2/) | Genuine leaf-view differentiation and the complete retained audit inverse |
| [H execution recovery](reports/primary_offline_H_recovery_v1/) | Verified recovery of the complete archived compiler/runtime inputs after Primary disconnection |
| [Beta27 comparison](tests/adam_beta27_power_f64_public16_v1/) | Fixed reference and complete baseline/candidate execution |
| [Large-step comparison](tests/adam_large_step_f64_public16_v1/) | Public state fill plan, fixed reference, raw native frames and complete replay |
| [Acceptance ledger](compatibility/full-acceptance.json) | Frozen upstream identities and complete subsystem requirements |
| [Canonical runtime guide](docs/current-runtime.md) | Canonical800 tools, full35 and original F64-view qualification |

The [history index](docs/history.md) retains older development lines. The previous long-form progress page remains available at its [immutable Git revision](https://github.com/TrillionniumFoundation/HeptaTorch/blob/6ca5981bbd6617a9d89f3ddf8ece06755412d9e0/README.md). Current instructions and implementation status are maintained here and in the linked implementation record.
