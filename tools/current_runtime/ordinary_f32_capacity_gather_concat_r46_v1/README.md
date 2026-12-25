# Ordinary F32 Gather/Concat CFG source capsule

This independent namespace reconstructs the complete `gather` and `concat_shape` bodies on the fixed, published 3e37 parent. The original F32 input/rank gates, all opaque FP/memory/error operations and all malformed/empty/rejected paths are covered by complete six-stage equivalence proofs. The functions keep their original ABIs, owner, imports and module edges. All other 4372 function bodies, 63 units and 14 client files remain byte-identical.

## Reproduce

Use the parent namespace `ordinary_f32_api_conv_frac_adam_r46_v1` at commit `35c164a75f5e97e9920a5a6d2776e875879300bc`. With that directory beside this namespace:

```sh
python3 -I -B -S rebuild.py --output fresh-gather-concat
```

Alternatively pass `--parent-namespace /absolute/path/to/ordinary_f32_api_conv_frac_adam_r46_v1`. The default verifies the exact 144 public parent files, restores all 2113 parent members, runs the complete nine parent source/client inverses, then reconstructs the current 82 source files and 14 clients and their full parent inverse. `--parent-restored` accepts an existing restoration but still revalidates it. Use a fresh output directory with assertions enabled.

The transform replays forwarding, constant-parameter projection, pure-expression cleanup, complete dead-parameter liveness, terminal-block sharing, then liveness again. Every stage includes the entire before/after function and its exact reverse. The scope verifier rechecks all original F32 guards and complete caller chains; the independent all-unit caller inventory also includes support units. Generic validation and other dtype/rank paths are unmodified and are not executed by these proofs.

## Original measurements and history

This donor's already completed cold build measured **−6220 bytes of .text**, **−4096 bytes of image size**, and **4096 bytes of image headroom**. `COLD_MEASUREMENTS.json` binds all 65 products, original processes and full link request. All 63 other objects are byte-identical. These are independent measurements, not added to another donor's savings and not a common-image or behavior qualification. Parent behavior scores are not inherited.

The original proof failure is preserved. `COUNT_FIELD_REPAIR.json` preserves the exact 740→739 input-inventory count correction, the complete projected before/after handoff objects, original byte digests and an exact private inverse. Only that field changed in the original handoff; no source/cold/behavior was repeated for the correction. Private artifact paths and original operator identities are explicitly projected with distinct public hashes, while their full original records remain privately bound. `HISTORY.json`, `PROVENANCE.json`, `REBUILD_WHOLE_INVERSE.json` and `LOCK.json` record the complete boundaries.

`--build-native` is an explicit optional future cold build using the fixed parent compiler/linker. It retains all 14 original limits and verifies every output byte against the original 65 products; it never runs the generated runtime or Torch. Publication validation only restored source and reread original products, without running a new cold build or numerical case.
