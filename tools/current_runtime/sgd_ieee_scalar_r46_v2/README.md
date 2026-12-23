# Frozen SGD IEEE scalar successor, revision 2

This package reconstructs the exact 4,068-function, 42-unit cumulative runtime with 20,608 external calls. It applies three complete HIA function replacements and three complete Python AST method replacements to the published cumulative F64-training source. All 14 compiler/linker limits remain unchanged.

The native image is 15,409,152 bytes, SHA-256 `f4cdb5ac49be6803af722ee1a91e0883a3647d73111278ab12df61bfde1ba8b0`. The active client changes only `heptatorch/optim.py` relative to the da844 parent. The original `_tensor._pack` remains frozen here; the later Python signaling-NaN encoding correction is a separate successor.

## Published dependencies

| Dependency | Commit | Namespace |
| --- | --- | --- |
| Base 4,065 source60/client14 | `3b12b57607668efb6e1aa87ee976e7991a088c89` | Supply the complete pinned base source and active client directories |
| Wire3 and Complex leaf, 170 files | `b814ed43578c30c1931000aa8421d0c10fe5bcdb` | `tools/current_runtime/cumulative_wire3_complex_leaf_r46_v1` |
| Ten F64 training functions and fixed tests, 58 files | `3343a51` | `tools/current_runtime/f64_training_dag_r45_v1` |
| Cumulative F64 training, 140 files | `cc364e6c9199fd01da0ac87f8df9d79dcf147f3c` | `tools/current_runtime/cumulative4068_f64_training_r46_v1` |

`CONTRACT.json` pins complete dependency indexes, all 60 before/after source members, all 14 before/after active-client modules, all 46 native products, the compiler/linker binaries and the Torch oracle. Ancestor images and raw test frames are not copied into this increment. The complete ancestor source is reconstructed through the pinned published entries.

## Reproduce from a new output directory

Use Python in isolated, no-bytecode, no-site mode for the public entries. Provide the package SHA-256 from the publication handoff as `OWN_INPUTS_SHA`. Each output must be absent and outside every input directory.

```sh
python3 -I -B -S PACKAGE/reconstruct.py \
  --base-source BASE4065_SOURCE60 --base-client14 BASE4065_CLIENT14 \
  --parent-package DA844_140_PACKAGE --wire3-package WIRE3_170_PACKAGE \
  --training-package F64_58_PACKAGE --output FRESH_SOURCE_ROOT \
  --inputs-sha256 OWN_INPUTS_SHA

python3 -I -B -S PACKAGE/build.py \
  --source FRESH_SOURCE_ROOT/candidate --client14 FRESH_SOURCE_ROOT/client14 \
  --compiler PINNED_STACK_MODULE_COMPILER --linker PINNED_STACK_LINKER_SESSION \
  --output FRESH_COLD_ROOT --inputs-sha256 OWN_INPUTS_SHA

python3 -I -B -S PACKAGE/run.py \
  --native FRESH_COLD_ROOT/native/heptatorch \
  --source FRESH_SOURCE_ROOT/candidate --client14 FRESH_SOURCE_ROOT/client14 \
  --wire3-package WIRE3_170_PACKAGE --training-package F64_58_PACKAGE \
  --torch-python PINNED_TORCH_PYTHON --output FRESH_ACCEPTANCE_ROOT \
  --inputs-sha256 OWN_INPUTS_SHA

python3 -I -B -S PACKAGE/evidence.py \
  --inputs-sha256 OWN_INPUTS_SHA --output FRESH_EVIDENCE_ROOT
```

For a source-only follow-up, `reconstruct.py` and `build.py` also accept `--source-inputs-sha256` instead of `--inputs-sha256`. `SOURCE_INPUTS.json` identifies the exact source transform, contract and public programs required for that use. Full publication validation uses `INPUTS.json`.

Reconstruction calls the unchanged da844 entry, applies all three native functions at their original owner and runtime positions, and applies the three AST methods with signatures and decorators unchanged. It verifies every other native body, import, export, owner and position; every other Python AST node; and all source/client bytes. It writes physical reverse copies of all 60 source files and all 14 active-client files back to da844. The parent entry separately verifies its complete inverse to the base 4,065 source.

The build starts 42 real compiler processes and one real linker in a fresh directory. It requires zero exit codes, complete stdout/stderr, exact inputs, unchanged limits and all 46 byte-identical products. No compiled objects are reused.

The acceptance entry executes the original 64-case scalar controller/worker from the published 170-file package and the unchanged training/composition controllers/workers from the 58-file package. Only image/client identity and local output/helper/oracle paths are rebound, with complete metadata inverses. Required outcomes are scalar64 64/64 with full ownership and fresh byte-for-byte wire replay; training8 8/8 with 6,640 compared fields, 208 owner audits and 16 fresh replays; and composition52 52/52 with 996 fields and 52 fresh replays. Training uses actual forward/backward, with no assigned substitute gradients. The Torch oracle is 2.15.0+cpu, git `d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`.

## Preserved failures and exact scope

This is a bounded SGD scalar improvement. It does not close all SGD, Complex autograd, all PyTorch APIs, or the later IEEE payload diagnostics.

* The first scalar candidate remains recorded at **56/64**. Its full original comparison report, controller, worker, plan, process receipts and stdout/stderr are included without changing expectations.
* The frozen v2 original 18-group regression remains **FAIL_PRESERVED** with authoritative exit 1. All 18 groups actually ran. Fifteen groups retain their original bounded outcomes; scalar64 improves from the historical 20/64 to 64/64, which the unchanged historical outer summary correctly flags as different.
* Both original 59-case v3 protocol matrices now show **50/59** under their unchanged refusal expectations. Eight common cases expect status 7 for positive infinity or NaN in lr, momentum, dampening or weight decay, while the expanded domain accepts them with status 0. The ninth original-control case is finite dampening -1.0, which was already a preserved failure; the next-control case is negative-infinite dampening. Labels, inputs, owner observations and predicates remain unchanged.
* The original Complex matrix remains **33/35** with its two tracked AD cases preserved. Complex factory24 and unsupported rollback32 retain their actual completed outcomes. No old image's PASS is transferred.
* The expanded 96-case diagnostic remains **38/96** on this frozen client/image: 48 F32 signaling-NaN input-encoding differences and 10 F64 length-3 mixed-payload priority differences; F64 length-8 cases are **24/24**. The Python boundary probe demonstrates `struct.pack('<f', ...)` preserving signaling bits on native Python 3.14.4 and quieting them on Torch Python 3.12.16. This package does not attribute that boundary difference to HIA `wrapped_f64_to_f32`, and does not include the later codec fix.

`EVIDENCE_SCOPE.json` states what is packed. `evidence.py` verifies and optionally exports lossless, individually indexed evidence archives without executing their contents. Complete reports, original fixed controls, relevant receipts and full process streams are retained; large historical per-frame raw traces remain at unchanged, fully pinned original paths instead of being duplicated. The new public run writes its own complete fresh outputs. Prior six numeric gates on the da844 parent are not claimed as executions on this SGD successor.
