# NLL private F32 pure-expression capacity candidate

This capsule reconstructs one complete candidate from the frozen CE source with native SHA256 03898630c2b579a909656a2c4c5d8819072d51ae85755fdb72b7b441a5a669c4. The parent is the sibling ordinary_f32_cross_entropy_r46_v1 namespace at commit 2dc860d8e4b2bd58c7e3d39a65210d22387a22a1. Its exact namespace lock and source-bundle identity are pinned.

Five existing functions change; no function or client is added. Four private NLL validators remove 48 duplicate or unused nontrapping integer and Boolean instructions. The fifth function changes only five blocks reached through the original kind 63270, dtype 0, rank 4, nonempty branch, removing another 14 pure instructions. Every original memory event, call, floating-point operation, checked operation, branch value and error path is preserved. The executable effect proof and complete before/after functions are included.

## Actual measured result

The independent original cold build compiled all 64 objects and linked the image. Executable object sections decreased by **1,104 bytes**. The image remains **16,777,216 bytes**, with **zero image-byte reduction and zero headroom**. The 62 other objects remain byte-identical to the parent. All 65 expected product hashes are in SOURCE_INDEX.json and COLD_MEASUREMENTS.json.

This is a **source and cold-build qualification only**. No native runtime behavior or Torch tests were executed on this candidate. The parent's CE cases and the separate cumulative 3,918 cases are not inherited. The separate common-image capacity blocker remains open.

## Restore and verify

From a repository checkout containing the fixed parent sibling:

    python3 -I -B -S tools/current_runtime/ordinary_f32_nll_private_pure_capacity_r46_v1/rebuild.py --output /a/fresh/output

Use --parent-namespace to specify the pinned parent location explicitly. The command restores that parent when needed, replays all eight complete parent source/client inverses, applies the five whole-function edits, replays the scoped effect proofs, and reconstructs the exact 82 parent source files and all 14 unchanged clients. A previously restored exact parent may be supplied with --parent-restored; its pinned restoration manifest, complete source verifier and source/client identities are still checked. Every output destination must be fresh.

## Optional exact cold reproduction

Add --build-native to invoke the bundled pinned compiler and linker. The script verifies all 64 object hashes, the exact linked image, all 65 subprocess records and source inputs, the full linker request, all 24,157 relocation records and the original 14 limits. It does not execute the resulting runtime or Torch.

Publication verification restores and checks source in a new destination and reads the already completed original cold products. It does not repeat cold compilation. The optional portable cold command is provided for independent reproduction; its publication-time execution is not claimed.

## Complete history and provenance

HISTORY.json binds the complete successful proof/source/cold controllers, requests, authoritative logs and prior sealing records. Public history strings recursively project private paths, hosts, job identifiers and encoded log addresses; PROVENANCE.json pins the complete original private handoff and whole-text inverse ledger. Production source and client bytes are never projected.

The first sealing launch remained unobserved and was explicitly fenced without claiming a product failure. A later sealing attempt failed only while serializing its final summary; its complete failure record is retained. The final handoff independently reread all original source, client and cold products. These history records do not change the source qualification or count as runtime tests.
