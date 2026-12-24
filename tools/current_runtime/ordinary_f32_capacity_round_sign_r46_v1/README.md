# F32 rounding and sign capacity source

This increment replaces three duplicated F32 function bodies with calls to existing functions whose whole bodies differ only in their declared names. It preserves the original branches, checked operations, ordered arguments, memory reads and floating point calls.

The aliases are `opt_in_rounding_f32_backward` and `opt_in_sign_f32_backward` to `opt_in_round_f32_backward`, and `rankn_rounding_f32_word` to `opt_in_round_f32_word`. All 4,361 existing signatures and owners, 64 units, 14 resource limits and module dependencies remain intact.

## Rebuild

Keep the adjacent `ordinary_f32_capacity_forward_clone_r46_v1` directory, published in [8c71b6f](https://github.com/TrillionniumFoundation/HeptaTorch/commit/8c71b6f005586581220bc86fe2b22dc62e7799f4). Its full manifest is pinned in `LOCK.json`.

```sh
python3 -I -B -S tools/current_runtime/ordinary_f32_capacity_round_sign_r46_v1/rebuild.py --output /tmp/heptatorch-round-sign-cold
```

The output directory must be new. `--parent-namespace` can locate the same pinned parent package elsewhere.

The rebuild verifies the full parent package, applies whole-function replacements, reconstructs all 82 parent source files, verifies all 14 unchanged client files, checks the complete equivalence proof and compiles every unit with the fixed toolchain. It reconstructs the ordered linker request and verifies all 65 processes and products.

The independently built donor image is 16,728,064 bytes, SHA-256 `92fe99132f333b92d1aadd21b23bb1856de6249f7b68dc529bb83cd8797dbe7d`. Its code sections shrink by 3,850 bytes and its image by 4,096 bytes against the pinned parent. Independent image savings must not be added together.

This package validates source equivalence and cold reconstruction. It does not execute the generated runtime or PyTorch, transfer behavior scores, change the default runtime or qualify the full PyTorch rewrite.
