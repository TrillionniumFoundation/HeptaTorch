# Rebuilding the F32 matmul chain and Adam/AMSGrad

The Make targets expose the complete FMA-to-double source chain, the double native build, the triple source transformation, and the AMSGrad and corrected Adam/AMSGrad source and native builds. Every source transformation emits HIA. Python coordinates source assembly and verification; it does not execute the runtime's tensor arithmetic.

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

Build the AMSGrad native image twice from that source chain:

```sh
make unified3424-amsgrad-runtime \
  UNIFIED_COMPILER=/absolute/path/to/stack-module-compiler \
  UNIFIED_LINKER=/absolute/path/to/stack-linker-session
```

This target supplies the complete triple parent, the eight-file builder snapshot shipped in `tools/current_runtime/owned_amsgrad3410_v1/builder`, and the original process supervisor required by the AMSGrad builder. `builder-lock.json` checks every snapshot byte. Five of these files differ from the repository's general builder paths, so the target selects the component's reproduced snapshot explicitly. Set `UNIFIED3424_AMSGRAD_BUILDER` only to another directory containing the same eight pinned files. It produces two fresh native images and compares all product bytes and modes. The native build is separate from executing the optimizer test matrix.

Build the corrected Adam/AMSGrad successor:

```sh
make unified3427-adam-runtime \
  UNIFIED_COMPILER=/absolute/path/to/stack-module-compiler \
  UNIFIED_LINKER=/absolute/path/to/stack-linker-session
```

Use `make unified3427-adam-source` for the complete HIA source alone. Both targets share the four earlier source prerequisites, then apply the scalar/tail correction to the exact AMSGrad source. The native target uses the same complete eight-file builder snapshot and independently builds and compares both images. Its executable is `native-first/heptatorch` below `UNIFIED3427_ADAM_OUTPUT`; numerical qualification remains bound to the source and image hashes recorded below.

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
| `UNIFIED3424_AMSGRAD_OUTPUT` | `build/unified3424-amsgrad-native` |
| `UNIFIED3424_AMSGRAD_BUILDER` | `$(CURDIR)/tools/current_runtime/owned_amsgrad3410_v1/builder` |
| `UNIFIED3427_ADAM_SOURCE_OUTPUT` | `build/unified3427-adam-source` |
| `UNIFIED3427_ADAM_OUTPUT` | `build/unified3427-adam-native` |
| `UNIFIED3427_ADAM_BUILDER` | `$(UNIFIED3424_AMSGRAD_BUILDER)` |

For example, a new combined source/native invocation can use:

```sh
make -j8 unified3395-double-runtime unified3424-amsgrad-runtime \
  UNIFIED3395_FMA_SOURCE_OUTPUT=build/run2-fma-source \
  UNIFIED3395_FMA_OUTPUT=build/run2-fma-native \
  UNIFIED3395_DOUBLE_SOURCE_OUTPUT=build/run2-double-source \
  UNIFIED3395_DOUBLE_OUTPUT=build/run2-double-native \
  UNIFIED3410_TRIPLE_SOURCE_OUTPUT=build/run2-triple-source \
  UNIFIED3424_AMSGRAD_SOURCE_OUTPUT=build/run2-amsgrad-source \
  UNIFIED3424_AMSGRAD_OUTPUT=build/run2-amsgrad-native \
  UNIFIED_COMPILER=/absolute/path/to/stack-module-compiler \
  UNIFIED_LINKER=/absolute/path/to/stack-linker-session
```

The final source for each stage is `aggregate.hepta` in that stage's source output. The double native executable is `build/native-first/heptatorch` below its native output. The AMSGrad native executable is `native-first/heptatorch` below its native output. Each builder also retains its independent `native-second` image.

## Source and native identities

| Stage | HIA functions | Complete source SHA256 |
| --- | ---: | --- |
| Corrected F32 tanh VJP / FMA | 3,395 | `b5a45c8d53ca2ea04921664b6dd9fc2b1338662ea25311f143753ee909f02dc9` |
| Bounded double F32 matmul | 3,395 | `efe1f0747ae8223b0b98a2b7accd47dbc3d7654c1535300d4c64bbbca0087890` |
| Bounded triple F32 matmul | 3,410 | `b1374c5f5a8f46588e9cbcc7e49e26a5e9f7ac24cb927cf776574b2024758b60` |
| Owned F32 AMSGrad | 3,424 | `2346dc3e40eb6950d04635d062d047082b1754cf11ff9a6b8619bbf4273486b2` |
| Corrected owned F32 Adam/AMSGrad | 3,427 | `e3727544e7035d1ef4966da56a7b646eb84a2a1edf90f6508436c2ceea2ec6cf` |

The double source contains 11,117,974 bytes. Its native builder requires two matching 29-unit, 94-product builds and the 12,525,568-byte native image `692ed27aea184b9ca3666d503ae72d0df2c34fd1166411837fb725ff993e10c3`.

The triple image has independently reproduced as 12,562,432 bytes / `f859ef0cb65642e2ab6e680497ad68437ac751afe8d3a9369cde82d352d8d3d7`, with 30 units and 97 products per build. The original 16 fixed graphs pass 324 tensor snapshots, 4,536 field comparisons, and lifecycle predicates against the actual fixed PyTorch reference. Their 26 complete reports are preserved in the [comparison archive manifest](../tests/training_f32_triple3410_fixed16_v1/evidence/actual-original14-comparison-v2/archive-manifest.json). The resource-sampled build and its independent full-input reader are tracked in [the shared strict admission package](../tests/training_f32_triple3410_shared_v1/README.md). The [completed strict build/custody/numerical join](../tests/training_f32_triple3410_fixed16_join_v1/evidence/actual-complete-join-v1/report.json) binds those actual observations to the same source and image, rereads all 1,250 inputs before and after the join, and qualifies the declared rank-5/rank-64 CPU F32 triple-matmul matrix. Its [complete resource archive](../tests/training_f32_triple3410_shared_v1/evidence/complete-resource-reports-v1/archive-authority.json) preserves all 42 original reports. This qualification is specific to the 3,410-function source and does not transfer to later sources.

AMSGrad adds a real `max_exp_avg_sq` Tensor and updates it in HIA. Its source stage preserves every byte of the parent through a complete inverse and leaves the ordinary Adam element kernel unchanged. Two actual native builds pass with 30 units and 97 matching products per build; the 12,599,296-byte image has SHA256 `29fe0981d7fc34033c68c2cc3195e5fa6eb83b512fc56c3030a1f67118889e31`. Five actual native control groups pass 229 command frames and 60 exact F32 checks, including independent maximum state, mutation, lifetime, parameter groups and None-versus-zero gradients. The [AMSGrad package](../tools/current_runtime/owned_amsgrad3410_v1/README.md) retains the native evidence. The completed original fixed-PyTorch matrix passed 14 of 16 cases and exposed two signed-zero differences in the shared lerp path. The complete original reference, failed native trajectories and terminals remain in [the original comparison evidence](../tests/owned_amsgrad3410_v1/fixed_evidence/README.md).

The 3,427-function successor corrects the shared ordinary Adam/AMSGrad scalar and tail coefficient. It adds three HIA helpers and changes two call sites, preserving all other 3,422 functions and the complete parent byte inverse. Two actual 30-unit/97-product native builds produce the identical 12,603,392-byte image `358069a990c2dc8a1179e74198c67a582568b18315c077d71acd7c7ed903b527`. This image passes all original 16 cases / 187 snapshots and all separately preregistered 68 cases / 408 snapshots, with zero mismatches. The extended matrix's 29,866 values are all bit-exact. The original five lifecycle groups also pass 229 frames and 60 exact F32 values. The unchanged original tolerance is absolute 1e-6 plus relative 1e-5, with exact signed zero and NaN-category equality. Complete new and old trajectories, paired products, fixed-runtime custody and authoritative terminals are retained in [the qualification](../tests/owned_adam_lerp3424_v1/evidence/qualification.json) and [implementation/evidence guide](../tools/current_runtime/owned_adam_lerp3424_v1/README.md). The optimizer domain retains the existing rank <= 4 admission; higher-rank optimizer support is separate.

## Combined Adam/AMSGrad and class-index CE/NLL

`make unified3444-adam-ce-source` composes both components into one 3,444-function HIA program. Its source is 11,250,197 bytes / `db68c77240d2d048de1ac3da3a7769144c6ca3b499af53d5888e140e0e50e3f7`. The actual source check recovers both complete component sources, verifies every SSA function and all calls, and preserves the original dense grammar. See [the joint source and build guide](../tools/current_runtime/joint_adam_ce3444_v1/README.md). A new source/image requires its own numerical qualification.

Use `make unified3444-adam-ce-runtime` with the same compiler and linker variables to build the combined candidate twice. `UNIFIED3444_ADAM_CE_SOURCE_OUTPUT` defaults to `build/unified3444-adam-ce-source`, `UNIFIED3444_ADAM_CE_OUTPUT` to `build/unified3444-adam-ce-native`, and `UNIFIED3444_ADAM_CE_BUILDER` inherits the corrected-Adam builder snapshot.

The AMSGrad, corrected-Adam and combined native entries resolve their path arguments before the native phases change working directories. This keeps default relative paths and overrides containing spaces bound to the intended files. The component builders retain their complete original source and predicates. [The real exec/cwd regression](../tests/native_path_arguments_v1/actual-result.json) preserves the old relative-path failure and the corrected execution.

## Verification scope

The double composer rechecks the complete 869-file source closure, the original 841/825-input ancestors, actual process records and complete streams. It also reruns the original source and parent-corruption checks before admitting the transformed source. See the [double source contract](../tools/current_runtime/portable_training_f32_double3395_v1/README.md) and [double native contract](../tools/current_runtime/portable_training_f32_double3395_cold_v1/README.md) for the preserved budgets and exact identities.

The published four-stage source graph at commit `07fe418e94c37942a0b266b863feaf9814281bc3` was executed in a fresh complete checkout with `make -j8`. It completed successfully in 394.991939 seconds, produced all four exact source hashes, and reread all 870 original and 887 copied inputs unchanged. Its complete outer streams, actual Make terminal and exact request are retained in [the actual source-Make result](../tests/f32_chain_make_source_v1/actual/report.json). This run performed source construction only. The original ambiguous launch remains UNKNOWN with a confirmed future fence; a separately identified execution supplies this result.

The extended Make wiring passes a combined nine-target `make -n -j8` invocation, including the corrected Adam/AMSGrad native target. Both default paths and explicitly overridden paths containing spaces were checked. All five source producers are scheduled once, and the new composer/native builder receive the same exact AMSGrad parent. This is a scheduling and argument check; the corrected source producer and its two native builds were independently executed as recorded in the optimizer evidence above.

These source and build targets do not promote the default runtime profile. The current triple implementation is bounded to the explicitly admitted graph domain, and source assembly does not establish full upstream operator or subsystem parity. [The full acceptance ledger](../compatibility/full-acceptance.json) remains the authority for the complete rewrite.

## Rank-n optimizer, class-index loss and I64 joint candidate

`make unified3466-training-source` derives the complete 3466-function combination from the corrected Adam parent. `make unified3466-training-runtime` builds that candidate twice with the same fixed toolchain and frozen eight-file builder. `UNIFIED3466_TRAINING_SOURCE_OUTPUT`, `UNIFIED3466_TRAINING_OUTPUT` and `UNIFIED3466_TRAINING_BUILDER` override its paths. The shared source producers remain prerequisites; the native adapter resolves paths before changing child working directories.

The isolated combined source run actually passed all complete source checks and both whole-parent inverses. The 13-target parallel dry run verifies seven source producers and four path-adapted native entries, including overrides containing spaces. [The joint source contract](../tools/current_runtime/joint_training3466_v1/README.md) gives exact domain and pending execution scope. The separate resource wrapper retains the original complete sampler, process cleanup and resource limits. New native and numerical evidence must be obtained for this exact image before any qualification or runtime promotion.

## Corrected class-index losses in the joint training candidate

`make unified3471-training-source` integrates the corrected3432 loss source with the rank-n optimizer and Int64 fix. Its actual source execution passed: 3471 functions,11316532 bytes, SHA256 `5df78f18e9d8296457ecd1a226485342dd83ccb4a39f6af26b8ec751cad25c6f`. Whole inverses recover both the previous3466 joint source and the corrected3432 loss source. `make unified3471-training-runtime` uses the same fixed builder and path adapter; its output variables use the `UNIFIED3471_TRAINING_` prefix. The [complete source/build contract](../tools/current_runtime/joint_training3471_v1/README.md) records the actual source result and pending native/numerical gates. The new fifteen-target scheduling check preserves all older entries, including the separately added3478 Int64 target.

The corrected3471 candidate has now completed the actual H source stage and resource-observed paired native build. Both30-unit builds reproduce all97 products and modes, producing12734464 bytes / `06c37b7cd5300cbd17e0b13b734ee9f2d98c6b367a11b93a650c093fbd745f6f`. All81 original resource samples and process cleanup/EOF gates pass. The [complete actual records](../tests/joint_training3471_v1/evidence/actual-H-paired-native-v1/publication-manifest.json) retain the exact source, both build reports and full original phase streams. These build results do not transfer the predecessor numerical qualifications; same-image numerical regressions remain separate.

## RMSprop F32 arithmetic source

`make rmsprop-math-source` composes the sixteen RMSprop arithmetic functions on the complete `unified3471-training-source` dependency. The resulting 3487-function source is 11,334,645 bytes, SHA256 `46f087409f845320d0179016ebec32aadb1392e483b42c1acf998d32c1fda4fe`. Every original 3471 function remains byte-identical. Set `RMSPROP_MATH_SOURCE_OUTPUT` to a fresh output directory; paths containing spaces are supported.

The fixed CPU F32 source-model comparison covers 26 cases, 124 snapshots and 1931 F32/F64 words with exact agreement, including the signed-zero checks and 41 absent-gradient skips. Alpha and its complement use independent F64-to-F32 conversions, and centered, momentum, weight decay and maximize follow the fixed PyTorch operation order. The complete source, interface and retained reference evidence are in `tools/current_runtime/rmsprop_math_f32_v1` and `reports/rmsprop_math_f32_v1`.

This target produces checked HIA source. The native mathematical fixture, full composed runtime build and public optimizer integration have separate acceptance gates. The existing runtime default and full-PyTorch coverage ledger are unchanged.

## Owned CPU F32 RMSprop source

`make owned-rmsprop3532-source` composes public optimizer kind 4 on `rmsprop-math-source`. The resulting full runtime contains 3532 functions and has SHA256 `1b6aac54a8684a847a8f016b2459632114e269b09335e8edb0738f6243d07420` (11,464,199 bytes). Set `OWNED_RMSPROP3532_SOURCE_OUTPUT` to a fresh output directory; quoted paths containing spaces are supported.

The existing public commands 71–79 provide create, step, zero gradients, parameter groups, lazy state queries, adding groups, and normal release. The option record keeps binary64 scalar options; the state inventory exposes independent step, square average, centered average, and momentum slots. All 16 mathematical functions and 3485 other parent functions remain unchanged; the two old dispatch bodies are preserved as exact aliases. See `tools/current_runtime/owned_rmsprop3532_v1/README.md` for the wire format and current CPU F32 profile.

This source target verifies composition and the whole-parent inverse. Public numerical acceptance binds a separate complete 3532-function build; the earlier 89-function RMSprop math fixture does not confer that acceptance.


## Reproduce public RMSprop acceptance from the checkout

The complete 3532-function runtime now passes its actual fixed-reference public comparison: 29 cases, 144 cycles, 1,521 tensor snapshots, 16,731 metadata fields, 5,076 F32 words and 6,393 public protocol frames, with zero differences. Its two independent native builds each contain 31 units and reproduce all 100 recorded products and modes. The retained [public acceptance records](../reports/owned_rmsprop3532_public_v1/README.md) bind the exact source, native image, reference and complete original process streams.

Run the following from a checkout to recover every saved observation and independently decode and compare all public responses:

```sh
make owned-rmsprop3532-public-replay
```

Set `OWNED_RMSPROP3532_PUBLIC_REPLAY_OUTPUT` to a fresh directory to choose the destination, including paths containing spaces. The command restores all 317 files from the eleven checked archive parts, verifies their complete byte identities, and writes `replay-report.json`. It uses Python's standard library and the original exact comparator; it starts no HIA or Torch process and does not rebuild or requalify the current runtime image.

The public matrix covers the original math suite's 25 F32-scalar-step-compatible cases and four public-interface extensions. The original 26-case math suite remains intact, including its separate F64 scalar step case. Public F64 scalar step support has a separate implementation and acceptance gate. These CPU RMSprop results establish this recorded domain; the full operator/subsystem ledger remains authoritative for the rewrite.


## RMSprop F32/F64 lazy scalar-step source

`make owned-rmsprop-default3542-source` extends the checked public3532 source with an ambient F32/F64 setting consumed by RMSprop's lazy scalar step. The target depends on `owned-rmsprop3532-source`, so shared parents are built once when both targets are requested. Set `OWNED_RMSPROP_DEFAULT3542_SOURCE_OUTPUT` to a fresh output directory. Only first state initialization uses the current setting; existing states keep their actual dtype across later setting changes.

The complete3542 source is 11,479,796 bytes with SHA256 `e2585890eb2a43c5ad64e7f37384c2dea48f57c90725b1a0c5adedfebc4fce9d`. Root actually recomposed the math3487, public3532 and default3542 stages from the recovered whole joint3471 image: all three exact source hashes and complete parent byte inverses passed. See [the source contract](../tools/current_runtime/owned_rmsprop_default3542_v1/README.md) and [actual root source chain](../reports/owned_rmsprop_default3542_v1/root-source-chain-v1/README.md). The setting currently serves RMSprop scalar state; other factories and optimizers are not covered by this setting. Native and numerical acceptance bind their own exact image.

## Replay all public RMSprop scalar-state dtype observations

`make owned-rmsprop-default3542-public-replay` reconstructs all 332 saved observation files, checks their complete identities, and runs the unchanged comparator over all 31 cases, 154 cycles and 1,740 snapshots. It verifies 7,691 public response frames, 19,140 metadata fields, 5,488 F32 words and 16 F64 scalar-step words, including the unchanged original 29-case regression. This target uses the Python standard library and replays saved data; it does not compile or execute the native image or import Torch.

The default fresh output is `build/owned-rmsprop-default3542-public-replay`. To select another empty directory, including a path containing spaces:

```sh
make -j8 owned-rmsprop-default3542-public-replay OWNED_RMSPROP_DEFAULT3542_PUBLIC_REPLAY_OUTPUT='/tmp/heptatorch scalar state review'
```

The retained build reports bind the original complete 3,542-function HIA source and its paired native image. This closes public F32/F64 scalar-step state behavior for F32 RMSprop parameters; full F64 parameter arithmetic and general `torch.set_default_dtype` remain separate contracts.

## Combined weighted loss and F32/F64 RMSprop source

`make weighted-rmsprop-saved3595-source` continues the complete source chain
through F64 RMSprop, the public F64 square-root route, weighted class-index losses,
and the corrected Saved geometry implementation. The complete prior weighted
and combined sources remain inputs to the source inverse checks.

`make weighted-rmsprop-saved3595-runtime` uses the existing resource-observed
paired-build driver. The [3595 build guide](building-weighted-rmsprop3595.md)
lists every new target, pinned tool identity, resource budget, and saved-data
replay command. Its [actual checkout-entry check](../tests/weighted_rmsprop_saved3595_checkout_v1/evidence/actual-v1/report.json)
executes all nine downstream source producers with shared parallel dependencies
and paths containing spaces, reproducing the complete 3595 source.
