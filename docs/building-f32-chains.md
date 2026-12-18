# Rebuilding the F32 matmul chain and AMSGrad sources

The Make targets expose the complete FMA-to-double source chain, the double native build, and the subsequent triple and AMSGrad source transformations. Every source transformation emits HIA. Python coordinates source assembly and verification; it does not execute the runtime's tensor arithmetic.

## Commands

Build the double-matmul source and two native images:

```sh
make unified3395-double-runtime \
  UNIFIED_COMPILER=/absolute/path/to/stack-module-compiler \
  UNIFIED_LINKER=/absolute/path/to/stack-linker-session
```

The dependency graph first composes the complete FMA parent. It then composes the double source and builds the FMA parent image. The double native builder starts after both prerequisites finish, and receives the actual FMA image through its required `--parent-native` argument. The original compiler, linker, process, source, and product checks remain in the existing builders.

Generate the complete HIA source through the fourth AMSGrad state:

```sh
make unified3424-amsgrad-source
```

This runs the FMA, double, triple, and AMSGrad source producers in dependency order. To stop at the triple source, use `make unified3410-triple-source`; to stop at the double source, use `make unified3395-double-source`. These source targets do not build or numerically qualify a native executable.

The shared FMA source prerequisite executes once when several targets are requested in one invocation, including `make -j8`. This prevents two recipes from trying to create the same FMA source directory. The FMA runtime target now depends on the source target instead of running a second source recipe.

## Fresh outputs

The producers intentionally require new output directories. Choose a new output set for another run; an existing output is evidence and is not silently overwritten.

| Variable | Default |
| --- | --- |
| `UNIFIED3395_FMA_SOURCE_OUTPUT` | `build/unified3395-fma-source` |
| `UNIFIED3395_FMA_OUTPUT` | `build/unified3395-fma-native` |
| `UNIFIED3395_DOUBLE_SOURCE_OUTPUT` | `build/unified3395-double-source` |
| `UNIFIED3395_DOUBLE_OUTPUT` | `build/unified3395-double-native` |
| `UNIFIED3410_TRIPLE_SOURCE_OUTPUT` | `build/unified3410-triple-source` |
| `UNIFIED3424_AMSGRAD_SOURCE_OUTPUT` | `build/unified3424-amsgrad-source` |

For example, a new combined source/native invocation can use:

```sh
make -j8 unified3395-double-runtime unified3424-amsgrad-source \
  UNIFIED3395_FMA_SOURCE_OUTPUT=build/run2-fma-source \
  UNIFIED3395_FMA_OUTPUT=build/run2-fma-native \
  UNIFIED3395_DOUBLE_SOURCE_OUTPUT=build/run2-double-source \
  UNIFIED3395_DOUBLE_OUTPUT=build/run2-double-native \
  UNIFIED3410_TRIPLE_SOURCE_OUTPUT=build/run2-triple-source \
  UNIFIED3424_AMSGRAD_SOURCE_OUTPUT=build/run2-amsgrad-source \
  UNIFIED_COMPILER=/absolute/path/to/stack-module-compiler \
  UNIFIED_LINKER=/absolute/path/to/stack-linker-session
```

The final source for each stage is `aggregate.hepta` in that stage's source output. The double native executable is `build/native-first/heptatorch` below its native output; `native-second` contains the independent second build.

## Source and native identities

| Stage | HIA functions | Complete source SHA256 |
| --- | ---: | --- |
| Corrected F32 tanh VJP / FMA | 3,395 | `b5a45c8d53ca2ea04921664b6dd9fc2b1338662ea25311f143753ee909f02dc9` |
| Bounded double F32 matmul | 3,395 | `efe1f0747ae8223b0b98a2b7accd47dbc3d7654c1535300d4c64bbbca0087890` |
| Bounded triple F32 matmul | 3,410 | `b1374c5f5a8f46588e9cbcc7e49e26a5e9f7ac24cb927cf776574b2024758b60` |
| Owned F32 AMSGrad | 3,424 | `2346dc3e40eb6950d04635d062d047082b1754cf11ff9a6b8619bbf4273486b2` |

The double source contains 11,117,974 bytes. Its native builder requires two matching 29-unit, 94-product builds and the 12,525,568-byte native image `692ed27aea184b9ca3666d503ae72d0df2c34fd1166411837fb725ff993e10c3`.

The triple image has independently reproduced as 12,562,432 bytes / `f859ef0cb65642e2ab6e680497ad68437ac751afe8d3a9369cde82d352d8d3d7`, with 30 units and 97 products per build. The original 16 fixed graphs pass 324 tensor snapshots, 4,536 field comparisons, and lifecycle predicates against the actual fixed PyTorch reference. Their 26 complete reports are preserved in the [comparison archive manifest](../tests/training_f32_triple3410_fixed16_v1/evidence/actual-original14-comparison-v2/archive-manifest.json). The resource-sampled build and its independent full-input reader are tracked in [the shared strict admission package](../tests/training_f32_triple3410_shared_v1/README.md).

AMSGrad adds a real `max_exp_avg_sq` Tensor and updates it in HIA. Its source stage preserves every byte of the parent through a complete inverse and leaves the ordinary Adam element kernel unchanged. Native and fixed-PyTorch AMSGrad execution are tracked separately in [the AMSGrad package](../tools/current_runtime/owned_amsgrad3410_v1/README.md).

## Verification scope

The double composer rechecks the complete 869-file source closure, the original 841/825-input ancestors, actual process records and complete streams. It also reruns the original source and parent-corruption checks before admitting the transformed source. See the [double source contract](../tools/current_runtime/portable_training_f32_double3395_v1/README.md) and [double native contract](../tools/current_runtime/portable_training_f32_double3395_cold_v1/README.md) for the preserved budgets and exact identities.

The new Make wiring was checked with a combined six-target `make -n -j8` invocation. That check verifies scheduling and complete CLI arguments; it is not an additional native execution. The separate recorded actual builds and numerical reports remain the execution evidence.

These source and build targets do not promote the default runtime profile. The current triple implementation is bounded to the explicitly admitted graph domain, and source assembly does not establish full upstream operator or subsystem parity. [The full acceptance ledger](../compatibility/full-acceptance.json) remains the authority for the complete rewrite.
