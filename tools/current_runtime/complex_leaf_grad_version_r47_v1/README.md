# Complex direct-leaf gradient versions

This package applies one whole-function increment to the frozen F64 self-root package from commit `2cc0735277570d49fbd8284cde5a1d56771fab17`. It reconstructs 82 source files and both complete 14-file Python clients, verifies the complete source inverse, and retains the original 64-unit DAG and all 14 limits.

Only `complex_ad_backward_r46_v1` changes. After the original checks and private gradient allocation, an unbound direct complex leaf receives one native version increment on its new private incoming copy. Existing gradients and computed graphs retain their original paths. The increment adds 12 instructions, two blocks, and four existing-helper calls; no ABI, imports, exports, signatures, or clients change.

## Recorded qualification

| Original population | Actual result |
| --- | --- |
| Cold build | 64 compilations + 1 link, all exit 0 |
| Focused canonical | 16/16, zero field differences |
| Focused matching | 16/16, zero field differences |
| Full original matching | 155/3043, up from 139; 16 additions, zero regressions |
| Remaining full-population failures | 2888 cases, 5358 fields; original exit 1 retained |

The exact image is `4a9a4adf7447fe9c2aa452755743986ccf49dd41e6d3b5fc9b58d347746d6fff` (16756736 bytes). The 3027 other complete observations are unchanged. Focused evidence includes 6716 frames and 324 complete Owner reads; the full-population collection verifies 198705 frames and 12783 Owner reads per endpoint.

## Offline command

```sh
python3 -I -S -B tools/current_runtime/complex_leaf_grad_version_r47_v1/materialize.py --output build/complex-leaf-grad-version-r47
```

The parent namespaces must be present beside this package; explicit parent-directory options support isolated worktrees. Output includes `candidate/source82`, `candidate/client14`, `candidate/canonical-client14`, and `MATERIALIZATION_REPORT.json`. This command reconstructs sources and verifies recorded evidence; it does not run native code, the compiler, or Torch.

Whole transformations, source/client endpoints, original controls, cold records, original job authorities, complete changed observations, and actual collection reports are included. Large full-population trace/Owner trees remain at pinned original locations; their complete prior reads are documented. Full SOURCE, a full PyTorch pass, long-session performance, and later combined-image qualification remain unclaimed. The earlier canonical F64 graph-query 0/4 result stays independent.

One historical metadata-writer start has an unknown acknowledgement. Its identity remains unresolved; this package binds the original execution and collector records directly and does not relabel that writer as successful.
