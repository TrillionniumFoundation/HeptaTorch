# Closed ordinary F32 CFG capacity candidate

This reproducible source capsule applies four complete function changes to the frozen **3e37724f** parent. The complete transformation and effect proofs cover eleven functions with actual ordinary F32, rank 0-4 entry gates; seven bodies remain unchanged. The four changed functions are Mish's inplace execution, nan-to-num and its private word helper, and PReLU's forward entry.

The actual complete cold build reduced machine code by **140 bytes** across two objects. The resulting image remains **16,777,216 bytes**, with **zero image reduction and zero remaining image space**. This candidate does not close the combined capacity blocker.

## What is preserved

All 82 parent source files have an exact reverse reconstruction, and all 14 client files remain byte-for-byte identical. All 4,374 original function ABIs and owners, all original imports, all 14 limits, and the module dependency graph remain unchanged. The complete CFG transformation preserves original opaque effects and arguments, and every eligible caller path ends at a real F32 and rank-at-most-four gate. Generic guards and other dtype routes are unchanged.

The capsule references the fixed sibling ordinary_f32_api_conv_frac_adam_r46_v1 at commit 35c164a75f5e97e9920a5a6d2776e875879300bc. PARENT_NAMESPACE.json binds its entire namespace. The original source, cold, authority and scope hashes are retained in PROVENANCE.json and HISTORY.json.

## Restore and verify source

From the repository checkout:

    python3 -I -B -S tools/current_runtime/ordinary_f32_capacity_closed_cfg_r46_v1/rebuild.py --output /a/fresh/output

The verifier checks the fixed parent namespace, restores its full contents, replays the nine original parent source inverses, applies the whole function edits, repeats all eleven effect proofs and actual caller and guard checks, and restores the complete parent 82 source files and 14 clients. The destination must be fresh. --parent-namespace can identify the fixed sibling explicitly. An already restored exact parent can be supplied using --parent-restored; its full inventory and original source verifier are still checked.

## Optional exact cold reproduction

Add --build-native to run the pinned HIA compiler and linker. The script checks all 64 resulting objects and the linked image against the original full hashes, verifies all 65 subprocesses and exact source inputs, reconstructs the linker request, and checks all 24,053 relocations. It never runs the resulting runtime or Torch.

Publication repeats the source restoration and proof checks and fully reads the already completed original cold products. Cold compilation is not repeated for publication. The portable cold command is provided for independent reproduction, with no publication-time cold execution claim.

## Qualification boundary

This is **source and cold-build qualification only**. No native runtime behavior or Torch cases were run for this candidate. The parent's 3,918 behavior cases are not inherited. Independent source candidates and their measured savings must not be combined arithmetically or treated as a qualified joint image.

All public scripts use relative capsule paths and caller-selected destinations. Private host paths and remote job identifiers are not needed.
