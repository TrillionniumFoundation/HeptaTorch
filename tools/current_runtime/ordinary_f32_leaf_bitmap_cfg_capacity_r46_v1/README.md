# Ordinary F32 leaf header bitmap and CFG capacity stages

This capsule reconstructs two sequential source stages from the frozen **3e37724f** parent at commit **35c164a75f5e97e9920a5a6d2776e875879300bc**. The complete parent namespace lock, 82 source files, 14 clients, 64 objects and linked image are pinned. The required parent sibling is `ordinary_f32_api_conv_frac_adam_r46_v1`.

Both stages change only `normalization_activation_leaf_header32_r46_v1` in its original owner, `normalization_activation_interop_low_r46_v1`. Every other complete function, typed ABI, export, import, actual call edge, module dependency and original limit remains unchanged. The original unique caller and the unchanged kind 0, dtype 0, rank at most 4 gates are included.

## Complete sequential proofs

The **bitmap** stage replaces 38 fixed offset comparisons with two fixed bitmaps. Its proof covers all u64 offsets: the complete 0–1023 partition and the remaining domain, including alignment, total checked shifts, and the unchanged geometry expression. It preserves the exact old branch and every other function block.

The **bitmap-cfg** stage starts from that exact bitmap body. It removes six transparent instruction-free blocks, rewrites seven edges, and removes 31 unused block parameters. The complete CFG projection verifies all original opaque reads, writes, calls, checked operations, branch conditions and returns in order. Every intermediate whole body and its inverse is retained.

## Actual existing cold-build measurements

| Stage | Executable bytes versus its immediate parent | Image bytes versus its immediate parent | Executable bytes versus original 3e37724f | Final image |
| --- | ---: | ---: | ---: | ---: |
| bitmap | −2,311 B | 0 B | −2,311 B | 16,777,216 B |
| bitmap-cfg | −2,444 B | −4,096 B | −4,755 B | 16,773,120 B |

The final image leaves **4,096 bytes** of headroom and has SHA256 `4b2e6125426b6f687c6612c06b7b137f45b6b6c9c04e71b55baa33077daa2ec5`. Both original cold builds compiled all 64 units and linked an image, with 4,374 functions and 24,053 relocation records. All 63 other objects remain byte-identical to the original parent.

The total was recomputed from the complete original, bitmap and CFG objects. It does not add page savings from unrelated candidates.

## Qualification boundary

These are **source and cold-build qualifications only**. No native runtime or Torch behavior was executed on either candidate. The parent's 3,918 behavior results are not inherited. The separate common-source capacity blocker remains open. Its image and behavior require their own actual validation.

## Restore and verify

From a checkout containing the exact parent sibling:

    python3 -I -B -S tools/current_runtime/ordinary_f32_leaf_bitmap_cfg_capacity_r46_v1/rebuild.py --output /a/fresh/output --variant all

The command verifies the whole capsule and parent namespace, restores the parent when needed, replays all nine original source/client parent inverses, and reconstructs both independent stage outputs from the original parent. It replays the bitmap and ordered CFG proofs and reverses each full 82-file tree to the original parent. All 14 client files remain unchanged.

Use `--variant bitmap` or `--variant bitmap-cfg` to select a stage. Use `--parent-namespace` to locate the exact fixed sibling, or `--parent-restored` for an existing exact restoration. The existing restoration identity and complete nine-parent verifier are still checked. All candidate outputs must be fresh.

## Optional exact cold reproduction

Add `--build-native` to compile each selected stage with the pinned original compiler and linker. The script verifies all 64 objects, the image, all 65 process records, exact compiler source inputs, complete link requests, relocation counts and the original 14 limits. It never executes the generated runtime or Torch.

Publication validation restores fresh candidate source trees and reads the already completed cold products. It does not repeat compilation.

## History and privacy

The complete proof, source and cold controllers, requests, authoritative stdout/stderr and original stage handoffs are retained. The independent bitmap review is included. Public history recursively projects private paths, host identifiers and encoded private log addresses; a private whole-text inverse ledger binds every projected file to its original bytes.

Production source, client bytes and transformation code are never privacy-projected. The bitmap proof core removes only its four provenance wrappers; its complete original proof and bindings remain in the projected history with both identities recorded. No failed stage or behavior result is promoted by this package.

## Preserved handoff correction

The first CFG handoff failed while checking the persisted proof request. The proof producer excludes both `program` and `transform`; the first handoff expected only `program` to be excluded. Its full controller, request, exit status, stdout and stderr remain in this package. The corrected handoff follows the actual unchanged request schema and repeats complete source/effect/inverse and existing-product checks using the completed independent root review. It does not repeat the ancestor admission, compilation, linking or native behavior.
