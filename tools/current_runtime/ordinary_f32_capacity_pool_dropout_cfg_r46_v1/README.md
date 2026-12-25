# Ordinary F32 Pool and Dropout CFG capacity delta

This source-only capsule restores one isolated candidate from the frozen **b3d7797c** MaxPool source. It contains all three whole function changes, executable six-stage CFG and effect proofs, exact forward and reverse edits for all 82 source files, the 14 unchanged client hashes, the complete F32 entry-scope binding, and all 65 expected cold products.

The fixed parent is the sibling [ordinary_f32_api_maxpool2d_r46_v1](../ordinary_f32_api_maxpool2d_r46_v1/README.md) capsule at source commit **649bd83ef5ca073507f4adc9a8cbf768028363f8**. Its full 139-file namespace lock is included as PARENT_NAMESPACE.json. The parent's source verifier reconstructs all four declared parent source/client trees.

## Measured isolated result

| Function or output | Actual machine-code change |
| --- | ---: |
| avgpool2d_options_r46_v1 | -5,277 B |
| dropout_command_transition32_r46_v1 | -56 B |
| dropout_saved_failure_source32_r46_v1 | -140 B |
| Total machine code | -5,473 B |

A complete cold build produced a **16,773,120 B** image, **4,096 B** smaller than this candidate's original parent. Image headroom is **4,096 B**. The remaining 61 object files are byte-identical to the parent. These values are actual isolated measurements, not estimated savings or a claim that the separate combined capacity blocker is closed.

## Preserved behavior contracts and qualification boundary

The transform forwards only proved control edges, substitutes proved constant block parameters, removes unused nontrapping pure values and block parameters, and merges complete alpha-equivalent terminal blocks. The complete six-stage proof is replayed during restoration. All original calls, floating-point operations, memory operations, trap-bearing operations, and their order remain covered by the proofs.

All 4,372 original function owners and typed ABIs, module dependencies, 14 original limits, and all 14 clients remain unchanged. The original AvgPool/MaxPool allocation, Dropout application-error contract, Saved/Storage/Version validation, and retained-object checks remain intact. Removing an unused SSA parameter does not clear a descriptor field, change a reference count, or relax a runtime check.

This candidate has **source and cold-build qualification only**. No native runtime behavior or Torch cases were executed. The parent's 1,394 behavioral cases are not inherited. Failed proof and intake predecessors, original transport-read failures, and the complete internal H histories remain bound by HISTORY.json and PROVENANCE.json. No failed attempt has been replaced with a passing record.

## Verify source restoration without compiling or running native code

From the repository checkout:

    python3 -I -B -S tools/current_runtime/ordinary_f32_capacity_pool_dropout_cfg_r46_v1/rebuild.py --output /a/fresh/output

The destination must be fresh. The script checks the exact capsule and parent namespace inventories, restores the parent, verifies all four original parent inverses, applies the full delta, replays the effects proofs, and reconstructs all 82 parent source files and the 14 unchanged clients.

Use --parent-namespace for an explicit fixed sibling location. An existing exact parent restoration may be supplied with --parent-restored; its complete inventory and original parent source verifier are still checked.

## Optional exact cold reproduction

Add --build-native to run the pinned HIA compiler and linker. Every compiler input, all 64 object files, the complete linker request, all 65 process records, and the linked image must match the original recorded bytes and hashes. The resulting runtime and Torch are never executed by this command.

Publication validation restores source, replays proofs, and rereads the already completed cold products. It does not repeat compilation or claim a new runtime result.

All executable paths are relative to the capsule or supplied as explicit fresh destinations. No private host paths, network addresses, credentials, or raw remote job identifiers are required.
