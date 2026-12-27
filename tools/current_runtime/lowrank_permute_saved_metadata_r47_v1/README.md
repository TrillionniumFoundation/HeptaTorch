# Low-rank permutation saved metadata: HIA source increment

This immutable source increment is based on the complete `owned_cast_graph_saved_metadata_r47_v1` package from commit `bdfd1c9a9c5d2c43041c29b188d7c7192bce447e`. Both directories must be present. The parent package is pinned by every physical file, SHA-256 and package tree in PARENT.json.

## Reconstruct

From a repository checkout:

```sh
python3 -I -S -B tools/current_runtime/lowrank_permute_saved_metadata_r47_v1/materialize.py --output /tmp/heptatorch-lowrank-permute
```

The output directory must be new. Use `--parent-package /absolute/path/to/owned_cast_graph_saved_metadata_r47_v1` when the frozen parent is elsewhere. The reader reconstructs all 82 source files and both complete 14-module clients under `candidate/`, verifies the exact whole-function and client inverses, and runs the original typed 64-unit source checker under all 14 unchanged limits. It verifies recorded original cold-build and matching terminal artifacts. This command does not execute a compiler, native binary, or PyTorch.

## Implementation

One HIA function changes: `native_f32_owned_graph_query_r46_v1` in `scan3920v1_27.hepta`. The new read-only action 5 validates an owned Node lease and returns the original, signed permutation arguments as unsigned 64-bit metadata words. Scope: F32 kind 48, ranks 0 through 4. The client preserves original raw axes for the native permutation request, retains existing normalized-axis validation, and exposes `PermuteBackward0._saved_dims` through native metadata. All 4,441 other runtime functions, the full public ABI, all other source units, and the other 27 client modules are unchanged.

Native wire: request words `[96, owned_lease, 7, 5, 0, 0, 0, 0]`; successful reply value 1 and payload `[1, rank, original_u64_axes...]`. Negative axes are preserved, including -1 as 18446744073709551615. Rank-n kind 44 and raw transpose parameters remain open.

## Recorded qualification

The original 64 compiles and one link all completed with exit 0, zero stderr, and complete output. One object changed; 63 objects are byte-identical to the parent. Native image: 16,728,064 bytes, SHA-256 `380aacfbe2082456de28d0a60d65a5f870c5f2a9185a4b19fbce3ec45dfaedd3`, within the original 16 MiB image limit.

The unchanged original 3,043-case comparison completed with actual exit 1: 110 matched, 2,933 mismatched, 5,562 field differences; 11 new complete passes and zero regressions against the parent. Full controls, raw original terminal files, summary, and source bindings are included. Large per-case trace files remain individually pinned in the original operator workspace and are not embedded in this source increment. Earlier precompiler source-envelope and control-parsing failures are retained under evidence/.

This source candidate does not promote the default runtime profile. Full SOURCE admission and full PyTorch qualification remain open. The recorded finite-case counts are not whole-project completion claims.
