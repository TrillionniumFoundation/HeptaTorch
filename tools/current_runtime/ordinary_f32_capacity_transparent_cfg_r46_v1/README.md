# Ten ordinary F32 transparent CFG capacity changes

This capsule reconstructs one isolated source and cold-build candidate from the fixed public Conv2d, Frac and Adam parent. It contains ten complete before/after HIA functions, the original transparent control-flow transform, complete per-function effect and caller proofs, arbitrary-zero/nonzero F32 entry proofs, and exact source-file patches and inverses.

The isolated build measured **10,637 fewer executable text bytes** and **8,192 fewer native-image bytes**. The resulting image is **16,769,024 bytes**, SHA-256 `9331828f68e034e65dcc41592b9310f8f6d445f63ea1b78209ed0c0da2f481e1`, leaving **8,192 bytes** under the original 16 MiB limit. These measurements apply to this fixed parent and candidate. They are not added to other independently measured savings, and they do not qualify a later combined image.

## Fixed parent and source reconstruction

The required sibling namespace is `ordinary_f32_api_conv_frac_adam_r46_v1` at parent commit `35c164a75f5e97e9920a5a6d2776e875879300bc`. The exact namespace name, all 144 parent members, entrypoint identities and source-bundle identity are fixed in `SOURCE_INDEX.json` and `PARENT_NAMESPACE.json`; those records are authoritative.

Run from a checkout containing the fixed parent namespace:

```sh
python3 -I -B -S tools/current_runtime/ordinary_f32_capacity_transparent_cfg_r46_v1/rebuild.py --output /tmp/ten-f32-cfg-source
```

If the parent is stored elsewhere, pass its directory with `--parent-namespace`. Use a new output directory. Assertions must remain enabled.

The default operation validates every capsule member, restores the parent's 2,113 records, verifies its nine complete parent source/client inverses, reconstructs the candidate's 82 source files and unchanged 14 client files, and restores all 82 immediate-parent source files. It reruns the fixed source validator and complete ten-function transformations, checks all original ABI and owner assignments, imports, exports, module dependencies and 14 limits, and reproduces the complete effect and universal F32 entry proofs.

No native program, Torch, compiler or linker is executed by that default source verification. Optional `--build-native` invokes the fixed compiler and linker from the parent package and requires all 65 cold products and all 24,042 relocations to match the recorded identities. It still does not run numeric behavior. Packaging reused and reread the original successful cold build; it did not invoke that optional mode.

## Exact changed functions

- `conv2d_tracking_core_r46_v1`
- `typed_index_select_previous`
- `layernorm`
- `l1loss3595_binary`
- `mse3608_raw_binary`
- `classnll3410_previous_cross_entropy_probs`
- `mm`
- `opt_parameter`
- `vector_shape`
- `native_softmin_protocol_nograd_softmax`

There are no new HIA functions or imports. All 4,374 original ABI/owner assignments remain, with 4,364 other function bodies, 60 other units, all module dependencies and all 14 clients unchanged. Four units change; 60 other cold objects remain byte-identical.

The transformation removes 21 instructionless forwarding blocks and shares 24 terminal blocks only when their complete typed parameter mapping, ordered opaque operations and result are alpha-equivalent. The ten bodies shrink from 202 to 157 blocks. Original invalid-input and non-F32 prefix blocks remain byte-identical. The existing F32 and rank-at-most-four guards are not changed.

Each full effect record retains the original representative-based gate evidence. `ARBITRARY_ZERO_NONZERO_PREFIX_PROOFS.json` adds the independently reviewed universal proof: original guard return words are classified by exact equality or inequality with zero, and all possible zero/nonzero assignments are checked along the complete original prefix. The public rebuild recomputes that proof byte-for-byte. It does not assume that success returns any particular nonzero word.

## Failure history and public projection

The original source-reader tuple/list comparison failure remains in `HISTORY.json`, together with both complete reader implementations and their exact one-edit inverse. The original 64 object compilations and link succeeded, after which a measurement assertion counted undefined imported symbols as definitions. The complete original and repaired ELF measurement functions and their exact filter correction are included. A read-only completion verified the existing 65 products; it did not repeat the build.

All six original jobs and their full output streams remain bound by original byte counts and digests. The two failure stderr records are public; only the single personal absolute source path in the reader failure is replaced by its explicit relative file path, with the original digest retained. Internal operator identities and full operational audit wrappers remain private and are identified by complete original digests. Every per-function public scope removes only artifact-path fields from digest-bearing references. Full private originals and exact inverse mappings are retained separately. The public files have their own distinct identities.

The public runner is derived from the fixed published shared-forward runner with four explicit whole-text edits. `rebuild-original.py` and `REBUILD_WHOLE_INVERSE.json` preserve that derivation.

## Qualification boundary

This capsule supplies source, equivalence proofs and measured cold-build capacity evidence. It performs no new numeric behavior qualification and inherits none of the parent's 3,918 behavior results. It does not close the full PyTorch rewrite or the combined-image capacity blocker. Original frozen behavior controls and all original limits remain unchanged.
