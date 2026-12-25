# F32 Conv pair: complete shared body after transparent CFG

This capsule reconstructs one independently verified source-only candidate. It applies the complete Conv pair transformation after the frozen ten-function transparent-CFG parent, preserving both original public ABI entries and their complete F32 validation prefixes.

## Exact scope

The two changed functions are `conv2d_tracking_core_r46_v1` and `conv_first_geometry`, both in `scan3920v1_19`. They call one new helper, `capacity_f32_conv2d_forward_body_r46_v1`, with literal modes 0 and 1 respectively. The complete runtime caller census contains only these two helper calls.

The original four prefix blocks in each entry remain byte-for-byte identical. The existing rank-4 checks remain inside the shared body. The proof distinguishes arbitrary zero and nonzero results of the original F32 validators, then restores each complete original control-flow body from its fixed-mode projection. All three original divergences in creation, argument order, and forward execution are retained. The helper has 36 blocks; its largest block has 13 parameters.

The candidate has 4,375 functions, 64 units, 82 source files, 14 unchanged client files, and 24,010 external call relocations. All 4,374 old function ABIs and owners remain fixed. The other 4,372 old function bodies and 63 other units remain identical. Imports, module dependencies, and all 14 original build limits are unchanged.

## Recorded independent cold result

The original cold build completed all 64 compilations and the link. This package rechecks those existing products and their complete input and process records; packaging does not repeat compilation or native execution.

| Measurement | Frozen transparent-CFG parent | Conv pair candidate |
| --- | ---: | ---: |
| Native image bytes | 16,769,024 | 16,748,544 |
| Image headroom under the original 16 MiB limit | 8,192 | 28,672 |
| External call relocations | 24,042 | 24,010 |

Total object text decreased by 19,337 bytes; the independently linked image decreased by 20,480 bytes. All 63 other object files are byte-for-byte unchanged. These measurements belong only to this parent and this candidate. They are not summed into any combined candidate.

No native or Torch behavior was run for this capacity change. No earlier 1,394, 3,918, or other behavioral score is inherited. The combined image capacity blocker remains open.

## Fixed dependencies

The direct parent is the complete 70-file namespace
[`ordinary_f32_capacity_transparent_cfg_r46_v1`](../ordinary_f32_capacity_transparent_cfg_r46_v1/README.md), published at commit `d7ea78927c1a4411b266be8e26e18f076791cf79`.

Its parent is the complete 144-file
[`ordinary_f32_api_conv_frac_adam_r46_v1`](../ordinary_f32_api_conv_frac_adam_r46_v1/README.md) source namespace. The exact parent locks are embedded as `PARENT_LOCK.json` and `GRANDPARENT_NAMESPACE.json`; the runner verifies complete membership, bytes, and file modes. It uses the original bundled compiler and linker without changing their bytes.

## Restore and verify source

From a checkout containing both sibling parent namespaces:

```sh
python3 -I -B -S tools/current_runtime/ordinary_f32_capacity_conv_pair_r46_v1/rebuild.py --output /tmp/heptatorch-conv-pair-source
```

The output directory must be fresh. The default run restores and verifies the fixed 2,113-file ancestral bundle and its nine reference-tree inverses, reconstructs the exact transparent-CFG parent, applies this capsule's complete source patch, and reconstructs the direct parent again. It verifies all 82 source files and all 14 client files, the complete mode and prefix proofs, the whole public-runner inverse, module dependencies, and every original build limit. It does not execute a compiler, linker, native test, or Torch.

Explicit paths can be supplied with `--parent-namespace` for the 70-file direct parent and `--grandparent-namespace` for the 144-file ancestral namespace. `--parent-restored` may point to a previously restored ancestral bundle; its restoration record and all original source and inverse checks are still verified.

## Optional exact cold reproduction

Use a separate fresh output directory:

```sh
python3 -I -B -S tools/current_runtime/ordinary_f32_capacity_conv_pair_r46_v1/rebuild.py --output /tmp/heptatorch-conv-pair-cold --build-native
```

Only this explicit flag compiles and links. The runner checks all 65 products, the complete reconstructed link request, fresh process records, and 24,010 relocations against the frozen candidate. It does not execute the resulting program or Torch.

## Evidence and failure history

`TRANSFORM.py`, `TRANSPARENT_CFG_TRANSFORM.py`, `EFFECT_EQUIVALENCE.json`, and the complete before, after, and helper bodies permit the two mode projections to be replayed. `F32_SCOPE.json` and the complete scope functions bind the actual caller and validator definitions. `PATCH.json` retains the exact source inverse.

`HISTORY.json` preserves all eight original job outcomes. The first cold-controller preparation failed because a metadata record supplied a duplicate `after` keyword; it did not execute a source gate or cold build. Its original stderr and complete preparation-controller before/after are retained with the exact two-name repair. The unrelated post-CFG9 proposal remains static-only and is not applied by this capsule.

`PROVENANCE.json` binds the complete private source, cold, handoff, and independent root-review records by byte count and digest. The public projection removes only path fields from digest-bearing artifact records. Full originals, all complete job streams, and exact private/public inverses remain preserved. The namespace is recursively scanned for personal paths, private network values, credentials, and nested encoded content.
