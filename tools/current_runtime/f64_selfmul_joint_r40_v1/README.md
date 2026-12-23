# HIA F64 self-multiply and saved-version increment

This package reconstructs a 3,963-function, 42-unit native HIA image over the published tracked-leaf seed v7 source at commit `cec925d0c52806a2c925a6beca537d8596be5450`. The exact source basis is `f64_seed_release_joint_r40_v7`, whose input index is 36,669 bytes with SHA256 `385e28b274808575b40646f8be4a985a2e192f76f5927f6970c56987f99bf8b9`.

The increment replaces 13 complete existing functions and adds 12 complete helpers. Three replacements change only calls to an exact local copy of `getw`; its ABI, full body, and called functions remain identical after renaming. There are no additional moves of existing functions between units. All 14 original compiler and linker limits remain unchanged. The actual ELF contains 32,707 external calls, leaving 61 calls below the fixed 32,768 limit.

## Supported behavior and boundary

A tracked F64 `as_strided` view can multiply itself at ranks 5 through 64, with 1 through 256 elements. Forward squares the values at their actual logical addresses. Backward uses the two separately rounded multiplication contributions and binary64 accumulation, keeps both parent references and both saved-variable records, and supports retained output gradients. The explicit self-multiply seed must satisfy the existing contiguous F64 seed contract. Distinct operands, the 257-element boundary, unsupported seed layouts or dtypes, and nonfinite contributions remain explicit refusal controls.

A fully validated contiguous tracked F64 root leaf can be filled under `no_grad`. The existing typed writer, version preflight, logical addressing, single version increment, and transaction completion are unchanged. Both saved values are checked before allocating backward gradients. Mutation before backward, and mutation after an earlier retained backward, therefore produce the actual native saved-version refusal while preserving prior gradients and object state.

The complete v7 external-seed helper is retained byte for byte, including arbitrary logical strides, three and five active axes, overlapping views, and leaf seeds with `requires_grad=True` and an existing own gradient. The paired 13-module frontend is unchanged. This package is a bounded increment; full PyTorch compatibility and all 17 subsystem gates remain open.

## Source and test provenance

The reusable saved-value implementation was independently checked against the public R41 commit `01655c73c79ca03d8c8bbe0b9f9c63efe761cc9d`. Both published archives were checked member by member; the static source transformation was run forward and backward; a fresh 42-module compilation and link reproduced its exact image; and its original16 and corrected self-multiply16 programs were executed successfully. Twenty complete native bodies are reused exactly. The joint gradient-public branch retains the previously qualified v7 chain validation.

The merged image was then freshly compiled and independently passed original16, self-multiply16, arbitrary-axis10, tracked-leaf6, original32 and multiview8. Every corresponding explicit lifetime audit and full wire replay passed. The merged image SHA256 is `f489c0206e094ea46d27a46a2550f5767caa9832a9cdfd6bdd0af46e1929d2dc`.

The self-multiply control program is the published corrected observer, without local edits. It verifies the real native status 6 in the context of the plain `RuntimeError` produced by public backward; it does not infer a status from an error message. Its original 16-case helper, numerical oracle, malformed-protocol controls, and cleanup logic are retained. The original16 public wrapper now requires all 16 cases to pass and accepts no remaining saved-value failures.

The six tracked-leaf comparisons use the unchanged frozen actual Torch observations from the parent package. Native reproduction does not import Torch. Original192 and original2130/14 retain their original fixtures, observations, semantic comparisons, signed-zero behavior and exact expected bytes. Their adapters change only actual source census, product identities and explicit execution paths; complete source inverses are checked.

## Public reproduction

Use unoptimized Python with `-I -S -B`, the complete repository containing the pinned parent packages, and the exact compiler and linker identified by `INPUTS.json`. Take the input digest from `QUALIFICATION.json`.

```sh
python3 -I -S -B tools/current_runtime/f64_selfmul_joint_r40_v1/run.py \
  --repository /absolute/path/to/HeptaTorch \
  --output /absolute/path/to/fresh-output \
  --compiler /absolute/path/to/stack-module-compiler \
  --linker /absolute/path/to/stack-linker-session \
  --inputs-sha256 INPUTS_SHA256
```

The entry restores all 60 native-source and frontend files from the pinned v7 package, writes and verifies a complete 60-file inverse, compiles all 42 units, links once, and verifies every object and the exact image. It succeeds only when all 48 independent controls, all 192 focused cases, and all original 2,130 numerical cases plus 14 protocol controls pass on that image. The original numerical population includes 2,134 native sessions and 358,756 checked fields. An optional `--evidence` directory can supply previously restored original evidence; required member hashes remain checked.

## Preserved failures

`history/MANIFEST.json` and its base64 archive parts retain the complete earlier source attempts, controllers, raw requests and responses, reports and failures. Only explicitly listed cold images, object files and link requests are excluded as rebuildable products; their source and process identities remain present. The originals were not changed or deleted, and every archived member was fully read back.

```sh
python3 -I -S -B tools/current_runtime/f64_selfmul_joint_r40_v1/restore_history.py \
  --output /absolute/path/to/fresh-history \
  --inputs-sha256 INPUTS_SHA256
```

The history restorer verifies the complete archive and every member's bytes, SHA256 and mode before reporting success. It executes no archived program. Published qualification evidence records each actual run and preserves failures separately from successful results.
