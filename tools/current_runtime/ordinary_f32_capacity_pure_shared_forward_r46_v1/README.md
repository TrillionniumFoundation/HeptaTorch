# Two isolated ordinary F32 capacity candidates

This capsule restores two separate candidates from the frozen **3e37724f** parent. It contains whole function deltas, exact forward and reverse source edits, executable effect proofs, full source and client hashes, and all 65 expected cold products. It references the fixed sibling ordinary_f32_api_conv_frac_adam_r46_v1 capsule at commit 35c164a75f5e97e9920a5a6d2776e875879300bc; the complete parent namespace lock is included as PARENT_NAMESPACE.json.

| Candidate | Whole function changes | Actual machine code change | Actual image change | Remaining image space |
| --- | --- | ---: | ---: | ---: |
| pure | Four F32 private functions; 21 pure instructions removed | -394 B | 0 B | 0 B |
| shared-forward | Six F32 forward entries plus one shared helper | -6,034 B | -4,096 B | 4,096 B |

Both figures come from separate complete cold builds of their own source. The source files, 14 clients, old function ownership and ABI, all 14 original limits, and module dependency contracts are checked. Six-forward sharing preserves Softsign's (x,x) record and SELU's original per-element phase reads. Its only removed import is a complete declaration with zero actual calls in that unit; the original global definition is unchanged.

## Qualification boundary

These are **source and cold-build qualifications only**. No native runtime behavior or Torch cases were executed for these candidates. The parent's 3,918 behavior cases are not inherited. The separate combined source still has a capacity blocker; isolated image reductions must not be added together or treated as a qualified combined image.

The previous RReLU alias experiment remains recorded as -20 B of machine code and 0 B of image reduction. Failed precursor source/proof attempts remain bound by HISTORY.json and the complete original handoff hashes in PROVENANCE.json.

## Verify the source without compiling or running native code

From the repository checkout:

    python3 -I -B -S tools/current_runtime/ordinary_f32_capacity_pure_shared_forward_r46_v1/rebuild.py --output /a/fresh/output --variant all

The script verifies the capsule and fixed parent namespace, restores the parent, replays all nine original parent inverses, applies each complete source delta, replays its effect proof, and reconstructs all 82 parent source files and all 14 unchanged clients. Every destination must be fresh. Use --parent-namespace to specify the fixed sibling explicitly. A previous exact restoration may be supplied with --parent-restored; its complete inventory and original source verifier are still checked. The all variant creates two independent source trees, not a combined candidate.

## Optional exact cold reproduction

Add --build-native and select either --variant pure or --variant shared-forward to invoke the pinned HIA compiler and linker. The script checks all 64 objects and the linked image against the original full byte hashes, verifies all 65 subprocesses and compiler inputs, reconstructs the complete linker request, and counts the original relocations. It never executes the resulting runtime or Torch.

Publication validation replays source restoration and proofs and reads the already completed original cold products. It does not repeat cold compilation. The portable cold command is provided for independent reproduction; its publication-time execution is not claimed.

All scripts use relative capsule paths and caller-selected fresh destinations. No private host paths, network addresses, credentials, or raw remote job identifiers are required.
