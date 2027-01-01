# HeptaTorch

HeptaTorch develops a PyTorch-compatible runtime in HIA. Its numerical kernels compile to a native Linux x86-64 executable; a Python client supplies the public transport interface. The current source contains **4,540 functions across 64 units**. The full PyTorch rewrite is in progress.

## Install and run the current HIA image

The self-contained **38b5a8b2 + MOV32** release includes the complete HIA source package, tested client and native image. Installation requires Python 3 on Linux x86-64 and uses the checked-in files without a network request.

```sh
python3 -I -S -B runtime/current38b5_mov32_release_v1/INSTALL.py --output "$PWD/.heptatorch-38b5"
python3 -I -S -B runtime/current38b5_mov32_release_v1/ENTRY.py --package "$PWD/.heptatorch-38b5/package" check
python3 -I -S -B tools/current_runtime/current38b5_mov32_release_v1/CHECK_INSTALL.py --installed "$PWD/.heptatorch-38b5" --entry "$PWD/runtime/current38b5_mov32_release_v1/ENTRY.py" --output "$PWD/.heptatorch-38b5-smoke"
```

Use new output directories. The installer verifies all **130 files /50,370,719 payload bytes** before creating the destination. The final command checks the installed source and runs actual F32 and BF16 SGD updates through the installed executable. See the [installation guide](runtime/current38b5_mov32_release_v1/README.md) and [complete installation records](reports/checkpoint208-root-review/ROOT_REVIEW.json).

A small F32 example uses the installed client:

```python
from pathlib import Path
import struct
import sys

installed = Path(".heptatorch-38b5").resolve()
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

## Verified behavior of this release

| Area | Actual result |
| --- | --- |
| HIA source and native build | 4,540 functions,44,504 blocks and210,332 instructions across64 units;64 fresh compilations plus one link pass |
| Compact executable | 16,441,344 bytes;331,776 bytes smaller than the same source compiled by the previous compiler;335,872 bytes below the original image cap |
| Whole machine readback | All64 objects and26,768 imported call occurrences pass;470,272-byte required stack;complete4,074,389-byte proof retained |
| Adam and AdamW | All28 fixed cases and252 stages match the preserved reference;84 real updates and20,363 complete frame pairs;rank0/4/5/17/64,AMSGrad,views,empty tensors and checkpoint restoration covered |
| Installed F32/F64 SGD | All48 fixed cases pass the independent exact dyadic oracle;5,640 complete frame pairs and88 version4 updates |
| Installed Half/BF16 SGD | All20 fixed cases and140 states match the preserved reference;14,816 complete frame pairs,120 version5 updates and300 successful public53 observations |
| Installed F32/BF16 smoke | Both rank5 cases and all64 frame pairs pass using the restored client and executable |
| Offline installation | All130 files /50,370,719 payload bytes restored and verified;installation uses no network |

[Checkpoint208](reports/checkpoint208-root-review/ROOT_REVIEW.json) binds each result to its exact source,client,image,original controls and resource limits. [Checkpoint210](reports/checkpoint210-root-review/ROOT_REVIEW.json) adds the complete original native65 source/tool/object archive and a new installed Half/BF16 cohort. The new release has local build and application results. [Checkpoint211](reports/checkpoint211-root-review/ROOT_REVIEW.json) publishes one new formal source/toolchain/native65/machine64 pipeline for this exact release,including a final whole-byte fresh-image comparison with the installed image. Its actual outcome will be recorded separately. The complete earlier formal CI archive is now retained,including all445 members and the original four stage outcomes.

Earlier source88f4 results remain in [Checkpoint196](reports/checkpoint196-root-review/ROOT_REVIEW.json), [Checkpoint197](reports/checkpoint197-root-review/ROOT_REVIEW.json) and [Checkpoint198](reports/checkpoint198-root-review/ROOT_REVIEW.json). In particular,the earlier Half/BF16 public20 and materialized42 cohorts and42 source components retain their own image identities. The two native cohorts share two fixture definitions. The [earlier release](runtime/current88f4_release_v1/README.md) and [earlier compact image](runtime/current88f4_mov32_release_v1/README.md) remain available with their original records.

## SGD repeated parameters

The [new SGD client](tools/current_runtime/sgd_duplicate_parameters_v1/README.md) supports repeated parameters within the same group, preserves the fixed upstream warning, executes each occurrence in order, shares momentum state and restores checkpoint parameter numbering. All **26 cases /261 stages** match the fixed reference across F32,F64,Half and BF16,including **18,164 frame pairs and222 ordered SGD commands**. The complete original reference,baseline failure,candidate outcomes,source changes and579-file record set are retained in [Checkpoint209](reports/checkpoint209-root-review/ROOT_REVIEW.json).

This tested client is available under `tools/current_runtime/sgd_duplicate_parameters_v1/source-v1/client/`. The offline release above still contains its original `c0a8abb6` client;integration of the repeated-parameter client into a new installable bundle is in progress.

## Work toward the complete PyTorch target

Full default acceptance is **0/2,590 operator schemas, 0/688 derivatives and 0/17 complete subsystems**. These counters measure complete target contracts; they do not count finite cases or implemented HIA functions. The authoritative target remains [full-acceptance.json](compatibility/full-acceptance.json).

The original four formal stages have passed for both the [88f4 release](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/53158700951) and the [compact compiler](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/53162950886). The original release also passed its complete fresh-image comparison with the installed release. A separate old/new machine reader passed all 2,545,769 instructions, 65,894 MOV32 replacements, 80,816 branches, 51,823 direct calls and both complete images under the original ABI. [Checkpoint206](reports/checkpoint206-root-review/ROOT_REVIEW.json) records the actual outcomes; the original88f4 CI archive is complete in Checkpoint208,while [Checkpoint209](reports/checkpoint209-root-review/ROOT_REVIEW.json) retains the complete compact CI archive and335,721,066-byte original machine-relation proof,including all original failure records. The rank-5–64 Adam second-step blocker is repaired and its fixed28-case native cohort passes completely. The repaired source is now integrated with the compact compiler and installable client. The fixed same-group repeated SGD cohort now passes. Current implementation work integrates that client into an offline release,extends native Adam/AdamW state and arithmetic to F64,and establishes the latest release's formal pipeline. Broader operator/dtype/layout/device behavior, automatic differentiation, accelerators, distributed execution, serialization, compiler export, data pipelines and final integration still require complete acceptance. Original source job 11116 remains UNKNOWN.

[Continuation records](docs/continuation-plan.md) retain the full checkpoint history. The [complete earlier README](docs/history/README-through-checkpoint198.md) is retained for historical context. License terms and upstream notices are in [LICENSE](LICENSE) and [NOTICE](NOTICE).
