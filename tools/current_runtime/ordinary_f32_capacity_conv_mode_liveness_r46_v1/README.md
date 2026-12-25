# F32 Conv mode liveness source capsule

This capsule reconstructs one private F32 Conv helper on the frozen Conv pair parent. It removes 10 dead block parameters carrying the mode value and their 29 corresponding edge arguments. The entry ABI, all 36 blocks, every original non-control instruction, branch condition, call, memory operation, checked operation, and error path are preserved. The only actual callers remain the two original wrappers with literal modes 0 and 1 and their complete F32 guards.

## Measured scope

The existing isolated cold build has 4,375 functions, 64 units, 65 compiler/linker products, and 24,010 relocations. Its native image is 16,748,544 bytes with SHA256 `28c4b8d3fbfcbdeb07d4121573ebe0a32b8fa07bb997add978761ecfaccc0f7f`.

Against the exact Conv pair parent, executable text decreases by **812 bytes**. Native image size changes by **0 bytes**, leaving **28,672 bytes** below the unchanged 16 MiB limit. All 63 other object files are byte-identical. These measurements concern this isolated source/cold build. Independent capacity measurements are not added together, and no cumulative capacity blocker is declared closed.

There is no new native or Torch behavior qualification. Earlier 3918, 1394, Conv, or optimizer test results are not transferred to this image. Publication validation executes source reconstruction and proof code only; it does not execute the compiler, linker, native runtime, or Torch.

## Fixed parent chain

The immediate parent is `ordinary_f32_capacity_conv_pair_r46_v1`, published at `b474a7e25de93e275db8304d9ee54d3be151b0b1`, with all 38 members locked by its original LOCK.json.

Its parents remain the 70-file `ordinary_f32_capacity_transparent_cfg_r46_v1` at `d7ea78927c1a4411b266be8e26e18f076791cf79` and the fixed 144-file `ordinary_f32_api_conv_frac_adam_r46_v1` at `35c164a75f5e97e9920a5a6d2776e875879300bc`. The original 2,113 restored members and nine complete ancestor inverses are verified by the original locked parent entrypoints. No parent file is changed.

With these four namespace directories beside each other, run:

```sh
python3 -I -B -S tools/current_runtime/ordinary_f32_capacity_conv_mode_liveness_r46_v1/rebuild.py --output /tmp/conv-mode-source-review
```

Explicit paths can be passed with `--parent-namespace`, `--ten-namespace`, and `--base-namespace`. An existing fixed 3e restoration can be supplied with `--base-restored`; all its fixed membership and bytes are still checked. The output must be a new directory.

The default operation restores the complete parent chain and the 82-file candidate and 14-file client tree, recreates the complete parent inverse, verifies all 4,375 ABIs and canonical owners, and checks actual imports, exports, dependencies and all 14 original limits. It recomputes two independent complete liveness fixed points, replays the original parameter projection validator, and restores the complete original helper text.

The optional `--build-native` runs the original locked compiler/linker pipeline and requires exact equality of all 65 products and the complete link request. This option is available for reproducibility; it was **not** used when validating this publication. Neither mode executes numerical behavior.

## Evidence and history

- `MODE_PROJECTION.json` preserves both complete helper bodies, every block's operations and edges, the full fixed-point sets, and the exact producer/verifier fragments.
- `PARAMETER_PROJECTION.json` is the original complete parameter projection result, unchanged.
- `MODE_TRANSFORM.py` contains the exact admitted projection function with a package-local artifact reader. `TRANSFORM_EXTRACTION.json` records the unchanged selected function and original full-input identities.
- `PATCH.json` reconstructs the runtime, actual owner unit, and manifest using exact complete regions and offsets. All patches are reversed and the entire 82/14 parent tree is compared.
- `REBUILD_WHOLE_INVERSE.json` contains five exact text edits deriving this runner from the locked Conv pair runner, with complete forward and reverse reconstruction.
- `COLD_MEASUREMENTS.json` and `OBJECT_MEASUREMENTS.json` retain all product identities and separate text/image measurements.
- `ROOT_INDEPENDENT_REVIEW.json` records the independent complete source/cold review. Its original digest remains in `PROVENANCE.json`.
- `HISTORY.json` preserves terminal status and complete-stream identities for eight original source, cold, preparation, seal and independent-review records, including both preparation failures.

The first source-entry preparation failed before dispatching source work because of a Python syntax error. The cold-entry preparation wrote correct frozen cold files, then failed while composing duplicate metadata keyword arguments. Both complete original scripts, requests, outputs and whole corrections remain in the private evidence handoff. Neither failure is erased or reclassified as successful source/cold execution. Original static and parent histories remain bound through their fixed handoff identities.

Public JSON projection only removes digest-bearing private artifact paths or rebinds them to byte-identical public files. Complete private originals and reversible projection records remain preserved. Public bytes have their own hashes and do not impersonate the original private bytes. Private encoded process streams are not published. Recursive JSON, declared hex/base64, source literals, personal paths, private addresses, and credential patterns are checked before publication.

`LOCK.json` fixes exact membership and hashes; the runner rejects extra files. All original F64/shared bodies, general geometry code, higher-rank paths, frozen controls, and behavior comparison policies remain unchanged.
