# HeptaTorch

HeptaTorch develops a PyTorch-compatible runtime in HIA. Its numerical kernels compile to a native Linux x86-64 executable; a Python client supplies the public transport interface. The current release contains **4,540 HIA functions across 64 units**. The full PyTorch rewrite is in progress.

## Install and run the current release

The **38b5a8b2 + MOV32 + repeated-parameter SGD** bundle includes the complete HIA source package, tested client and native image. Installation requires Python 3 on Linux x86-64 and uses the checked-in files without a network request.

```sh
python3 -I -S -B tools/current_runtime/current38b5_mov32_sgd_duplicates_release_v1/release-v1/INSTALL.py --output "$PWD/.heptatorch-38b5-sgd"
python3 -I -S -B tools/current_runtime/current38b5_mov32_sgd_duplicates_release_v1/release-v1/ENTRY.py --package "$PWD/.heptatorch-38b5-sgd/package" check
python3 -I -S -B tools/current_runtime/current38b5_mov32_sgd_duplicates_release_v1/CHECK_INSTALL.py --installed "$PWD/.heptatorch-38b5-sgd" --entry "$PWD/tools/current_runtime/current38b5_mov32_sgd_duplicates_release_v1/release-v1/ENTRY.py" --output "$PWD/.heptatorch-38b5-sgd-smoke"
```

Use new output directories. The installer verifies all **130 files /50,371,611 payload bytes** before creating the destination. The final command checks the installed source and runs actual F32 and BF16 SGD updates through the installed executable. The [installation guide](tools/current_runtime/current38b5_mov32_sgd_duplicates_release_v1/README.md) describes the complete 47-part archive and its checks. [Checkpoint212](reports/checkpoint212-root-review/ROOT_REVIEW.json) records the new installed-client executions.

A small F32 example uses the installed client:

```python
from pathlib import Path
import struct
import sys

installed = Path(".heptatorch-38b5-sgd").resolve()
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

## Verified behavior

| Area | Actual result and exact scope |
| --- | --- |
| HIA source and native build | 4,540 functions, 44,504 blocks and 210,332 instructions across 64 units; 64 fresh compilations plus one link pass |
| Compact executable | 16,441,344 bytes; 331,776 bytes smaller than the same source compiled by the previous compiler; 335,872 bytes below the original image cap |
| Whole machine readback | All 64 objects and 26,768 imported call occurrences pass; 470,272-byte required stack; complete 4,074,389-byte proof retained |
| Repeated-parameter SGD client | All 26 fixed cases /261 stages match the reference on image0193559b with cliente2030a19; 18,164 frame pairs and 222 ordered updates; F32, F64, Half and BF16 |
| Newly installed F32/F64 SGD | All 48 original unique-parameter cases pass the independent exact dyadic oracle on the new bundle; 5,640 frame pairs and 88 version4 updates |
| Newly installed smoke | Both F32/BF16 rank5 cases and all 64 frame pairs pass with the new bundle |
| F32 Adam and AdamW baseline | All 28 fixed cases /252 stages match the reference on the same image with preceding clientc0a8abb6; 84 updates, rank0/4/5/17/64, AMSGrad, views, empty tensors and checkpoint restoration |
| Half/BF16 SGD baseline | All 20 fixed cases /140 states pass on the same image with preceding clientc0a8abb6; 14,816 frame pairs, 120 version5 updates and 300 public53 observations |
| Offline installation | All 130 files /50,371,611 payload bytes restored and verified without network access |

The new bundle changes only `client/heptatorch/optim.py`. Its other 13 client files, all 113 source-package files, the image and the complete source entry are byte-for-byte equal to the preceding release. New installed SGD48 and smoke runs retain the original 90 CPU-second, 120 alarm-second, 150 outer-second and 2 GiB limits. Both processes exited zero with complete streams and all owned processes gone. The complete 386-member release record set is retained with every source relation and raw trace.

## SGD repeated parameters

SGD supports repeated parameters within one group, emits the established upstream warning and executes each occurrence in order. Repeated occurrences share momentum state; checkpoint numbering reuses the final occurrence's index for the same object. Sharing a parameter across different groups remains rejected. The [source changes and original cohort](tools/current_runtime/sgd_duplicate_parameters_v1/README.md), including baseline constructor failures and the original process-observer failure, are preserved in [Checkpoint209](reports/checkpoint209-root-review/ROOT_REVIEW.json). This client is included in the current installation above.

The [complete F64 high-rank client and native20 records](tools/current_runtime/adam_rankn_frontier_v1/f64_rank64_native20_v1/README.md) are now retained,including all14 client files and the complete206-member raw application archive. [Checkpoint215](reports/checkpoint215-root-review/ROOT_REVIEW.json) also retains all861 original low-rank source,build and application files. Its compression process exceeded its declared CPU bound;that original failure is preserved and grants no resource qualification. Independent byte restoration passed its original bounds. A new offline F64 bundle is undergoing installed regressions.

## Source and release verification

[Checkpoint208](reports/checkpoint208-root-review/ROOT_REVIEW.json) binds the compact38 source, native build, machine readback and original installation to their exact inputs. [Checkpoint210](reports/checkpoint210-root-review/ROOT_REVIEW.json) adds the complete original native65 record set and installed Half/BF16 cohort.

The [exact38b5 formal run](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/53174234280) completed successfully at commit `0cca47e6`, attempt1. Its source, toolchain, native65 and MACHINE64 stages are followed by a whole fresh-image comparison. The run fixes the preceding release's c0a8 client; all588 original artifact files /192,385,639 decoded bytes and the complete log are now retained in [Checkpoint216](reports/checkpoint216-root-review/ROOT_REVIEW.json). The new duplicate-parameter bundle has its own installed-client executions described above.

The [earlier 88f4 formal run](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/53158700951) and [compact compiler formal run](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/53162950886) also passed their original stages. Checkpoints208 and209 retain their complete original archives. A separate reader checked all 2,545,769 old/new instructions, 65,894 MOV32 replacements, 80,816 branches, 51,823 direct calls and both complete images. Earlier numerical cohorts retain their original source, client and image identities.

## F64 Adam and AdamW implementation

The [native F64 increment](tools/current_runtime/adam_f64_inline_state_v1/README.md) enables ranks0–4 through three HIA state functions and the existing native F64 arithmetic. Twenty F64 cases and four F32 controls passed all24 cases /216 stages against a fixed reference, including72 real updates, views, AMSGrad, empty tensors and checkpoint restoration. The step scalar remains F32; moments match the parameter dtype. Independent MACHINE64 passed all64 objects and26,770 imported call occurrences for image `c4141147`.

[Checkpoint213](reports/checkpoint213-root-review/ROOT_REVIEW.json) retains the exact complete source changes, portable113-file reconstruction, client14, original build/reference/native reports and machine proof. This source is a separate candidate from the installable38b5 bundle above. The [rank5–64 successor](tools/current_runtime/adam_f64_rank64_state_v2/README.md) now passes its own complete source gate, fresh native65, independent MACHINE64 and exact113-file reconstruction. Its new native20 application passes all20 cases /180 stages /60 updates against the fixed reference, with15,027 complete frame pairs under the original90 CPU /120 alarm /150 outer seconds and2GiB limits.

## Work toward the complete PyTorch target

Full default acceptance is **0/2,590 operator schemas, 0/688 derivatives and 0/17 complete subsystems**. These counters measure complete target contracts; they do not count finite cases or implemented HIA functions. The authoritative target remains [full-acceptance.json](compatibility/full-acceptance.json).

The rank5–64 F32 Adam second-step blocker is repaired. The compact source and repeated-parameter SGD client now have an installable bundle with passing regressions. Native F64 Adam/AdamW now reaches rank64 with a passing20-case lifecycle cohort and complete build records. Current work installs the new F64 bundle, checks repeated-parameter Adam and implements the missing Half/BF16 Adam routes. Broader operator, dtype, layout and device behavior, automatic differentiation, accelerators, distributed execution, serialization, compiler export, data pipelines and final integration still require complete acceptance. Original source job11116 remains UNKNOWN.

[Continuation records](docs/continuation-plan.md) retain the checkpoint history. The [earlier full README](docs/history/README-through-checkpoint198.md), [original release](runtime/current88f4_release_v1/README.md), [earlier compact release](runtime/current88f4_mov32_release_v1/README.md) and [preceding compact38 release](runtime/current38b5_mov32_release_v1/README.md) retain their original records. License terms and upstream notices are in [LICENSE](LICENSE) and [NOTICE](NOTICE).
