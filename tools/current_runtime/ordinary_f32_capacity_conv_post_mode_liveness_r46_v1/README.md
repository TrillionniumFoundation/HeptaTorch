# Complete F32 Conv block-parameter liveness after Mode

This source-only capsule applies the complete least fixed point to the private `capacity_f32_conv2d_forward_body_r46_v1` helper after the frozen Conv Mode capsule. It removes 11 inactive, non-mode block parameters and their 32 corresponding edge arguments. The earlier Mode stage removed 10 mode parameters and 29 edge arguments; that history is verified separately.

The entry ABI, owner, all 36 blocks, every original non-control operation, branch condition, destination, call, and the two existing F32 rank-4 wrappers remain unchanged. The full 82-file source tree and 14 client files are restored, and every parent inverse is verified. The fixed 14 build limits remain unchanged.

## Measured qualification

The original isolated build ran all 65 cold-build processes successfully. Compared with its Mode parent, executable text decreased by **1,008 bytes** and the linked image decreased by **4,096 bytes**, to **16,744,448 bytes**. Image headroom is **32,768 bytes**. All 63 other object files were byte-identical.

Native SHA-256: `0804482be4c5178e2d61855269131114f9599c8dddfe5997e9a8e3c6b1b97c5a`.

No native numerical behavior or Torch test was executed for this capsule. No earlier numerical qualification is inherited, and no shared-image capacity closure is claimed. The failed first handoff script is preserved in the private evidence with its full logs and exact correction; it did not change the source or cold-build products.

## Restore and verify

With the fixed sibling capsules present, run:

```sh
python3 -I -B -S rebuild.py --output /tmp/conv-post-mode-source
```

The entry checks exact namespace membership and hashes for the Mode parent, Conv Pair, ten-function CFG, and base source capsule before restoring them. It replays the original complete fixed-point producer, an independent synchronous solution, the full parameter verifier, and the earlier Mode projection. It then verifies all source identities, typed ABIs, owners, module dependencies, imports, exports, and parent inverses.

For explicit paths, use:

```sh
python3 -I -B -S rebuild.py --output /tmp/conv-post-mode-source \
  --parent-namespace /path/to/published-mode-capsule \
  --pair-namespace /path/to/published-pair-capsule \
  --ten-namespace /path/to/published-ten-cfg-capsule \
  --base-namespace /path/to/published-base-capsule
```

Use `--base-restored /path/to/exact-base-restoration` to reuse a fixed base restoration; its complete membership and content are still verified. Add `--build-native` to request a fresh 65-process build with the pinned toolchain from the base capsule. That command checks every produced object, the full linker request and linked image against the recorded original products; it does not execute native behavior.

## Provenance and publication projection

`LOCK.json` fixes every member of this capsule. `SOURCE_INDEX.json` fixes all four parent namespaces, complete source identities, the patch, proofs and 65 original products. `REBUILD_WHOLE_INVERSE.json` preserves the exact five whole-region changes from the published Mode runner; its cold-build function is unchanged.

The complete original 22,362-byte liveness producer and 4,450-byte parameter verifier are included byte-for-byte. The selected production proof function is also unchanged. Only declared artifact paths and explicitly identified dependent artifact records in proof JSON are rebound to the corresponding public files. The private/public ledger preserves both complete documents and every ordered forward/reverse edit; all HIA and mathematical/control-flow proof contents remain unchanged.
