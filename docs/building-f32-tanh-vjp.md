# Building the F32 tanh VJP successor

This complete-checkout entry reconstructs the corrected 3395-function HIA runtime from 841 pinned source inputs and builds two fresh native images. The source is 11,117,679 bytes with SHA-256 `b5a45c8d53ca2ea04921664b6dd9fc2b1338662ea25311f143753ee909f02dc9`; the native image is 12,525,568 bytes with SHA-256 `c203122e7e0fe2e89b0035336a2f52c228d99f4a8c5a02eb1a6460d7994938f7`.

## Source and paired native build

```sh
make unified3395-fma-runtime \
  UNIFIED_COMPILER=/absolute/path/to/stack-module-compiler \
  UNIFIED_LINKER=/absolute/path/to/stack-linker-session \
  UNIFIED3395_FMA_SOURCE_OUTPUT=build/tanh-vjp-source-attempt1 \
  UNIFIED3395_FMA_OUTPUT=build/tanh-vjp-native-attempt1
```

Both output directories must be absent. The Make recipe completes source production before native compilation, including with parallel Make. The compiler and linker must match the complete identities in the [unchanged builder lock](../tools/current_runtime/portable_training_f32_tanh_vjp_cold_v1/builder-lock.json). The existing stack-budget toolchain workflow supplies these tools.

For source only:

```sh
make unified3395-fma-source UNIFIED3395_FMA_SOURCE_OUTPUT=build/tanh-vjp-source-only
```

For native compilation from already completed source:

```sh
python3 -I -S -B tools/current_runtime/portable_training_f32_tanh_vjp_cold_v1/build.py \
  --source-work build/tanh-vjp-source-only \
  --compiler /absolute/path/to/stack-module-compiler \
  --linker /absolute/path/to/stack-linker-session \
  --output build/tanh-vjp-native-from-existing-source
```

## Implementation and checks

The one-function HIA fix computes the tanh derivative with the existing integer F32 `fmaf(-y,y,1)` and then separately multiplies the incoming gradient. The sigmoid block, the outer gradient multiply and the other 3394 function bodies remain unchanged. The [exact rounding analysis](../tools/reviews/f32_tanh_backward_rounding_v1/README.md) records the original 24 differing fields and the split-versus-fused rounding cause.

Source production rebuilds the original complete 825-input parent. It executes the original FMA source checks using the actual parent reports and complete process streams from this checkout. All original SSA, call ABI/DAG, parser, route, readonly, scalar closure and eight source corruption checks remain; four additional controls reject changed source identity, a missing original phase, a false original exit status and a false stdout EOF claim.

Native admission reads all 841 source inputs, both actual successor source phases and all four actual parent phases. Each of the two builds has 29 units and 94 products. The controller compares every product byte and mode, reads all products and original reports again, and preserves the original image, object, instruction, function, process, stack and Owner limits.

## Actual execution and qualification

The complete-checkout source execution finished with exit code 0 in 381.142445 seconds. The two native phases finished with exit code 0 in 40.108320 and 39.120088 seconds; both reproduced the exact native identity above. The paired report is 248,447 bytes with SHA-256 `3d923a0172075ed7cc478819e387e1459282b40df937503236f10352827d3f85`.

The source and native output directories retain their complete reports and process records. Native output includes the two product sets under `build/native-first` and `build/native-second`. Repository evidence is retained with the [portable source package](../tools/current_runtime/portable_training_f32_tanh_vjp_v1/) and [paired native package](../tools/current_runtime/portable_training_f32_tanh_vjp_cold_v1/).

Original strict16, retained96 and full35 consumer qualifications are tracked by their actual executions. These source and native build results grant reproducibility for this candidate. The [full PyTorch acceptance ledger](../compatibility/full-acceptance.json) continues to govern whole-project completion.
