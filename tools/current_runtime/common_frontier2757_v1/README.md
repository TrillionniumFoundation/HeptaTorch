# Combined HIA runtime: typed clone, I64 gcd/lcm and F64 leaf gradients

This candidate combines three exact successors of the same common2711 source. It contains 2,757 HIA functions; that number is a compiler function census, not a PyTorch operator coverage percentage.

| Component | Fixed source | Added functions | Replaced parent functions |
| --- | --- | ---: | ---: |
| Typed clone on common2711 | common2748, 8b3ec3da… | 37 | 15 |
| Signed I64 gcd/lcm | common2719, c11d8cbf… | 8 | 1 (`command`) |
| Direct F64 leaf seed version | common2712, 5dacf7e4… | 1 | 1 (`f64ad_seed`) |

The composer requires every complete input source hash, verifies each component's full byte-for-byte inverse to common2711, requires disjoint changed functions and added names, and preserves every transplanted function body exactly. It also verifies the complete combined inverse, the native call graph and the direct call signatures of transplanted functions.

The actual source composition passed and produced 9,040,778 bytes with SHA256 `3683993a43f03bd068aac6f6fd7dbc2849f0a19e1e85b394204ddd7c1941ecd3`. Native compilation and combined numerical gates are separate requirements; component results do not qualify this new image.

```bash
python3 -I -S -B tools/current_runtime/common_frontier2757_v1/build.py \
  --parent /absolute/path/to/common2711/aggregate.hepta \
  --typed /absolute/path/to/common2748/aggregate.hepta \
  --gcd /absolute/path/to/signed2719/aggregate.hepta \
  --f64 /absolute/path/to/common2712/aggregate.hepta \
  --compiler /absolute/path/to/stack-module-compiler \
  --linker-image16 /absolute/path/to/image16-session-linker \
  --output /absolute/path/to/fresh-common2757-build
```

An optional `--repo-root` selects the existing pinned partitioner and image16 portable builder checkout. The new build directory records all four source inputs, compiler/linker identities, complete composition proof, native process output, per-unit build products and the original native receipt. Build-only output leaves runtime qualification false.
