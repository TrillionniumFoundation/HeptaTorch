# HeptaTorch

HeptaTorch develops a PyTorch-compatible runtime in HIA. Its numerical kernels compile to a native Linux x86-64 executable; a Python client supplies the public transport interface. The current source contains **4,540 functions across 64 units**. The full PyTorch rewrite is in progress.

## Install and run the current HIA image

The self-contained **88f4da16** release includes the complete HIA source package, tested client and native image. Installation requires Python 3 on Linux x86-64 and uses the checked-in files without a network request.

```sh
python3 -I -S -B runtime/current88f4_release_v1/INSTALL.py --output "$PWD/.heptatorch-88f4"
python3 -I -S -B runtime/current88f4_release_v1/ENTRY.py --package "$PWD/.heptatorch-88f4/package" check
python3 -I -S -B tools/current_runtime/current88f4_release_v1/CHECK_INSTALL.py --installed "$PWD/.heptatorch-88f4" --entry "$PWD/runtime/current88f4_release_v1/ENTRY.py" --output "$PWD/.heptatorch-88f4-smoke"
```

Use new output directories. The installer verifies all **130 files /50,679,842 payload bytes** before creating the destination. The final command checks the installed source and runs actual F32 and BF16 SGD updates through the installed executable. See the [installation guide](runtime/current88f4_release_v1/README.md) and [complete installation records](reports/checkpoint199-root-review/ROOT_REVIEW.json).

A small F32 example uses the installed client:

```python
from pathlib import Path
import struct
import sys

installed = Path(".heptatorch-88f4").resolve()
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

## Compact-compiler installation candidate

A separate [compact-compiler package](runtime/current88f4_mov32_release_v1/README.md) is now installable offline. Its 16,441,344-byte image saves 327,680 bytes. A fresh installation restored all130 members, and its actual F32/BF16 SGD smoke passed both cases and all64 complete frame pairs. [Checkpoint205](reports/checkpoint205-root-review/ROOT_REVIEW.json) retains the original controls and complete execution records. Its formal four-stage CI and separate whole old/new machine relation have passed; their complete original records are tracked separately.

## Current verified behavior

| Area | Observed result | Complete records |
| --- | --- | --- |
| HIA source and cold build | 113-file source package; 64 fresh compilations and one link; 16,769,024-byte executable under the original 16 MiB image cap | [Checkpoint 196](reports/checkpoint196-root-review/ROOT_REVIEW.json) |
| Whole machine readback | All 64 objects and 26,763 imported call occurrences; 470,176-byte required stack | [Checkpoint 196](reports/checkpoint196-root-review/ROOT_REVIEW.json) |
| F32/F64 SGD | 48 native cases, 5,640 complete frame pairs, 88 version-4 updates; all 288 data fields match the fixed reference | [Checkpoint 196](reports/checkpoint196-root-review/ROOT_REVIEW.json) |
| Half/BF16 public SGD | Original 20-case cohort passes all 140 states, including the repaired BF16 materialization case; separate 42-case cohort passes all first updates | [Checkpoint 197](reports/checkpoint197-root-review/ROOT_REVIEW.json) |
| Low-precision source components | All 42 fixed components pass the unchanged interpreter and resource bounds; 3,402 reference-field comparisons match | [Checkpoint 198](reports/checkpoint198-root-review/ROOT_REVIEW.json) |
| Offline installation | All 130 payloads restored; complete source read and two real installed native updates pass | [Checkpoint 199](reports/checkpoint199-root-review/ROOT_REVIEW.json) |
| Self-hosted compiler | All 17 bootstrap processes pass; two self-hosted generations match exactly at 716,800 bytes, 12,288 bytes below the original compiler | [Checkpoint 202](reports/checkpoint202-root-review/ROOT_REVIEW.json) |
| Compact-compiler runtime | Same 4,540 HIA functions compile through all 65 tools to 16,441,344 bytes; actual saving 327,680 bytes, with 335,872 bytes of image capacity available | [Checkpoint 203](reports/checkpoint203-root-review/ROOT_REVIEW.json) |
| Adam/AdamW rank-N candidate | Source38b5 repairs legitimate held-view state roots. All28 native cases pass all252 fixed-reference stages,84 updates and20,363 complete frame pairs; ranks0/4/5/17/64,AMSGrad,strided/empty inputs and checkpoint restoration are covered | [Checkpoint207](reports/checkpoint207-root-review/ROOT_REVIEW.json) |
| Adam38 whole machine readback | All64 fresh objects and26,768 imported call occurrences pass; required stack470,272 bytes; complete4,082,426-byte proof retained | [Checkpoint207](reports/checkpoint207-root-review/ROOT_REVIEW.json) |

Each result applies to its identified source, image, inputs and original limits. Historical failures remain in the records. The two native low-precision cohorts share two fixture definitions; their combined 62 executions are not 62 distinct fixtures.

## Work toward the complete PyTorch target

Full default acceptance is **0/2,590 operator schemas, 0/688 derivatives and 0/17 complete subsystems**. These counters measure complete target contracts; they do not count finite cases or implemented HIA functions. The authoritative target remains [full-acceptance.json](compatibility/full-acceptance.json).

The original four formal stages have passed for both the [88f4 release](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/53158700951) and the [compact compiler](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/53162950886). The original release also passed its complete fresh-image comparison with the installed release. A separate old/new machine reader passed all 2,545,769 instructions, 65,894 MOV32 replacements, 80,816 branches, 51,823 direct calls and both complete images under the original ABI. [Checkpoint206](reports/checkpoint206-root-review/ROOT_REVIEW.json) records the actual outcomes; complete CI archives and the full machine-relation transport follow separately. The rank-5–64 Adam second-step blocker is repaired and its fixed28-case native cohort passes completely. Integration of that source with the compact compiler and the installable client is in progress. Broader operator/dtype/layout/device behavior, automatic differentiation, accelerators, distributed execution, serialization, compiler export, data pipelines and final integration still require complete acceptance. Original source job 11116 remains UNKNOWN.

[Continuation records](docs/continuation-plan.md) retain the full checkpoint history. The [complete earlier README](docs/history/README-through-checkpoint198.md) is retained for historical context. License terms and upstream notices are in [LICENSE](LICENSE) and [NOTICE](NOTICE).
