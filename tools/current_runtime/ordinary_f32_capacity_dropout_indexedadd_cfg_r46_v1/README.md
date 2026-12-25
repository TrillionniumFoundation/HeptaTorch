# Bounded F32 Dropout and IndexedAdd CFG capacity source

This source-only capsule reproduces two whole-function control-flow transformations on the fixed `ordinary_f32_api_conv_frac_adam_r46_v1` parent, commit `35c164a75f5e97e9920a5a6d2776e875879300bc`. It preserves existing F32, rank-at-most-four and index-protocol guards, original opaque operations and their order, typed ABIs, owners, imports, exports, and all fourteen resource limits.

## Recorded result

The original complete cold build produced 64 objects and one linked image. Text decreased by **5,405 bytes**; image size decreased by **4,096 bytes**, to **16,773,120 bytes**, with **4,096 bytes** of headroom. Native SHA-256: `62cbddd49f725c5ac189d963559ec8991f5fbf06abae500343b317279c0e76be`. The 62 unmodified objects remained byte-for-byte equal to the parent. These are independent source and cold-build results. They do not inherit the parent's behavioral qualification or close the cumulative image-capacity blocker.

## Reproduce source

Use Python with assertions enabled, from a checkout containing this namespace and its fixed parent namespace:

```sh
python3 -I -B -S tools/current_runtime/ordinary_f32_capacity_dropout_indexedadd_cfg_r46_v1/rebuild.py --output /tmp/heptatorch-dropout-indexedadd-source
```

The default restores all 2,113 fixed parent payload members, verifies all 144 parent namespace members and nine complete parent inverse trees, rebuilds the new 82-file source and 14-file client trees, writes and checks their complete parent inverses, and replays the original six proof stages and all fourteen zero/nonzero/protocol partitions. Canonical definitions remain distinct from support-unit definitions with the same names. The default command does not execute the compiler, linker, native image or Torch.

For an explicitly requested source-only cold build, append `--build-native`. This uses the fixed parent toolchain under unchanged limits, runs all 64 compiles and the link, and verifies every product, compiler input, full link request and all 24,052 relocation records against the recorded identities. It does not execute native or Torch behavioral tests. `--parent-namespace` selects the same exact fixed parent at a different path. `--parent-restored` accepts an existing exact restoration and still runs the complete parent verifier and nine inverses.

## Evidence and privacy

`SOURCE_INDEX.json`, `PATCH.json`, the complete before/after functions, `TRANSFORM.py`, both complete six-stage effects, `PREFIX_VERIFY.py`, and `ARBITRARY_ZERO_NONZERO_PREFIX.json` bind the transformation. `COLD_MEASUREMENTS.json` binds all 65 existing products. `HISTORY.json` retains the preparation failure and recorded static/source/cold stages; failed attempts are not relabelled as product successes. `REBUILD_WHOLE_INVERSE.json` recovers the complete published BatchNorm runner used as the implementation template.

Public evidence uses explicit projections with distinct public byte hashes: digest-bearing private artifact paths are omitted, a declared two-parent scope summary is selected from complete original records, and exact personal-home paths in the original failure stream are replaced with stable placeholders. Complete originals, audit identities, streams and projection inverses remain in the private handoff. No opaque encoded private audit stream is published. The namespace lock verifies all public members, sizes, hashes and modes; publication validation scans JSON strings, Python literals and declared encodings recursively.

Only `indexed_add` and `view_previous_native_dropout` change. There are no new functions, imports or numerical implementation, and no new behavioral qualification.
