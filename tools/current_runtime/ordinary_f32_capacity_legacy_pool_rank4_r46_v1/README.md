# Ordinary F32 legacy Pool rank-4 CFG capacity capsule, r46

This frozen source capsule changes only the existing `pool2d` function in `scan3920v1_19`, after its original F32 and rank-4 admission checks. It preserves the complete function ABI, every original owner, all 14 build limits, all imports and exports, all module dependencies, and all 14 client files.

The original 45-block function becomes 34 blocks. Four empty transfer blocks and seven terminal blocks with identical ordered operations under SSA parameter renaming are shared. The complete original blocks b0 through b13 remain byte-for-byte unchanged. The proof treats the result of `valid_f32` as arbitrary zero or arbitrary nonzero and retains the original parameter and rank checks. It does not assume one particular nonzero value. The actual caller, `softmin_protocol_previous_command`, and the full `valid_f32`, `valid`, and `tensor_dtype` bodies are included and checked against the restored source.

## Measured isolated result

The original cold build completed all 64 compiles and one link with no reused objects.

| Measurement | Result |
| --- | ---: |
| Functions / units | 4,375 / 64 |
| Source / client files | 82 / 14 |
| External call sites | 24,010 → 24,007 |
| Aggregate executable text change | −2,524 bytes |
| Final image change | −4,096 bytes |
| Final image size | 16,744,448 bytes |
| Headroom under the unchanged 16 MiB limit | 32,768 bytes |
| Other objects byte-for-byte unchanged | 63 |

The final image SHA-256 is `b62c3c771b2952dc19eff750d3eeadb8b7e3c31d99326fd6b5e052f7fa3f9c06`. The three fewer static call sites come from shared terminal blocks; each dynamic path retains its original reads, writes, floating-point operations, checked operations, calls, errors, and return values.

This is source and cold-build qualification only. No native behavior or Torch test was executed for this candidate or its packaging. No parent behavior score is transferred. The cumulative image-capacity blocker remains open; isolated savings are not added to another image without an actual combined build.

## Frozen dependencies

Place this namespace beside these complete namespaces:

- `ordinary_f32_capacity_conv_pair_r46_v1`, source commit `b474a7e25de93e275db8304d9ee54d3be151b0b1`.
- `ordinary_f32_capacity_transparent_cfg_r46_v1`, source commit `d7ea78927c1a4411b266be8e26e18f076791cf79`.
- `ordinary_f32_api_conv_frac_adam_r46_v1`, source commit `35c164a75f5e97e9920a5a6d2776e875879300bc`.

Every parent namespace is checked for exact membership, complete file bytes, hashes, and modes. The base payload restores 2,113 members, the frozen compiler and linker, and all nine original parent inverses. No remote download is performed.

The public runner is derived from the already published Mode runner, source commit `a3f1c83ea5454708de6c0bf5b042b4accff192e6`. Its complete original text is included as `REBUILD_TEMPLATE.py`, and `REBUILD_WHOLE_INVERSE.json` replays all ten exact whole-file edits in both directions. This is a code-template relationship only: the candidate source parent remains Conv Pair. No Mode, post-Mode, rejected four-kernel, or rejected Pool-options source changes are introduced. The complete cold-build function is unchanged from the runner template.

## Restore and verify source

From the repository root:

~~~sh
python3 -I -B -S tools/current_runtime/ordinary_f32_capacity_legacy_pool_rank4_r46_v1/rebuild.py --output /tmp/legacy-pool-rank4-source
~~~

The output directory must not already exist. Assertions must remain enabled. The default operation restores and verifies source only. Optional `--parent-namespace`, `--ten-namespace`, and `--base-namespace` arguments select complete copies of the same pinned namespaces. `--base-restored` may select an existing exact base restore; all original checks still run.

The runner independently reapplies the complete original CFG transform, compares the complete effect proof, checks all caller and guard bodies, verifies protected prefix blocks, regenerates the exact manifest updates, reconstructs the full parent source and clients in reverse, and checks every original ABI and owner. Private operator paths are absent from the runnable package.

## Rebuild the exact native image

~~~sh
python3 -I -B -S tools/current_runtime/ordinary_f32_capacity_legacy_pool_rank4_r46_v1/rebuild.py --output /tmp/legacy-pool-rank4-cold --build-native
~~~

This explicitly requests a fresh 65-process cold build with the frozen tools. Every object, input, process record, relocation count, ordered link request, and final native image must match the archived pins. The runner does not execute that native image or Torch.

## Preserved evidence and boundaries

`HISTORY.json` binds the complete original source, cold, preparation, and handoff records. The first source-control preparation failure is retained; it came from parsing a unit without its required unit flag, before any source gate or cold build. The earlier intake failure and both rejected Pool-options candidates remain separately identified. They are not source donors for this capsule.

All original private requests, identities, complete stdout/stderr streams, failures, and double-inverse projection records are retained in the publication handoff. The public package includes normalized provenance with complete digests and no privately encoded log streams. `ROOT_INDEPENDENT_REVIEW.json` records the separate full source/inverse and existing-cold review.

This change does not alter the existing Pool options implementation, any shared F64 body, or the fixed image and compiler limits.
