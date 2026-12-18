# RMSprop CPU F64 square-root routing correction (3583 functions)

This source-only overlay changes one call in `rmsprop_f64_math_denominator` from `native_f64_sqrt_word` to `l9_f64_sqrt_word`, the existing helper used by the public `native_f64_sqrt` operation. The previous complete denominator body is retained as `rmsprop_f64_sqrt_previous_denominator`. No public opcode, state layout, optimizer option, F32 update, or scalar-step dtype rule changes.

The fixed PyTorch source at d0f2af8b66b20da4baa50644c0cd3f887a2eae2e dispatches the CPU square-root operation from `UnaryOpsKernel.cpp` through `vml::vsqrt`. The double specialization in `vml.h` uses the MKL VML high-accuracy route when MKL is enabled. The generic vector square-root method alone does not describe that dispatch. These primary files are preserved whole in the parent F64 source bundle at c8f0b56e792950f9bb699ef4edc02b7b2b0bdc34, under `tools/current_runtime/owned_rmsprop_f643582_v1/reference/`; see that bundle's source index for exact paths and byte identities.

## Preserved failed comparison

The previous 3582 paired image completed all 63 normal public cases, 314 cycles and 3,660 snapshots. The strict independent fixed-reference join reported two differences: the same fourth F64 momentum value after the first defined-gradient step and immediately before the next step in `f64_parameters_options_c0_m1_w1_x1`. Native had `c008f97bee72f453`; fixed reference had `c008f97bee72f452`. All 31 previously qualified public cases retained zero differences. The complete unmodified failure report and complete native case are included with this source bundle. This source bundle does not qualify either image numerically.

For that ordinary finite input, the equal square-average word is `3fd7419999999998`. The generic correctly rounded square root is `3fe34a3679ace5a1`; addition of epsilon yields `3fe38a3679ace5a1`. Exact finite rational division rounds to the observed previous native result. The adjacent square-root word produces the fixed-reference result. This arithmetic observation and the independent source routing identify the call being corrected; the required new paired build and complete unchanged 63-case native comparison must establish actual behavior.

## Source contract

The complete 3582 parent is pinned and restored byte for byte, and all 3,581 unmodified parent bodies remain equal. Both changed/retained functions are checked using the inherited typed SSA/CFG source checker. The original full partition/build gates remain responsible for the entire composed program, including its frozen owner and RNG dependencies. The original sixteen F32 math helpers remain equal. All original build limits, process terminal requirements, resource limits and whole-file controller inverses are retained.

The default dtype mechanism remains scoped to RMSprop's lazy scalar-step creation. Its F32/F64 selection is independent of the parameter and moment dtypes; existing steps keep their own dtype. Other factories and optimizers are not extended. The public matrix uses normal finite, contiguous CPU tensors of ranks 0–2, options centered/momentum/weight decay/maximize, lazy None and defined zero gradients, parameter groups, state reads and normal close. It does not qualify the entire PyTorch API or every source-supported rank/layout.

## Reproduce source composition

```sh
python3 -I -S -B compose.py --parent /absolute/path/to/parent3582.hepta --output /fresh/output
```

`native-source-manifest.json` freezes all source and controller inputs. `build.py` and `resource_build.py` retain the exact original paired build and resource gates. Build and public numerical reports are separate from this source admission report.
