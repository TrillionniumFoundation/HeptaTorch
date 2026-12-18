# Building the complete-checkout 3395 candidate

The corrected tanh VJP successor has its own [complete-checkout source and paired native build entry](building-f32-tanh-vjp.md).

This entry reconstructs the 3395-function HIA runtime from all 825 pinned source inputs in the checkout. It executes the original 759-input ancestor chain, the original F32 nonleaf and tanh components, and the complete joint composer. Its source is 11,117,635 bytes, SHA-256 `fc490a6d79ef389fb86b2fa4ba7a398589ef7931a8bfe0477a0bd8403ea86795`.

## Source and two fresh native builds

```sh
make unified3395-runtime \
  UNIFIED_COMPILER=/absolute/path/to/stack-module-compiler \
  UNIFIED_LINKER=/absolute/path/to/stack-linker-session \
  UNIFIED3395_SOURCE_OUTPUT=build/joint3395-source-attempt1 \
  UNIFIED3395_OUTPUT=build/joint3395-native-attempt1
```

The source directory and native directory must both be absent. Use new output names for another attempt so each complete set of requests, logs, terminal records and products is preserved. The Make target executes source production before native compilation even when make is run with parallel jobs.

The compiler must be 729,088 bytes with SHA-256 `b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f`; the linker must be 450,560 bytes with SHA-256 `63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68`. They are the same tools pinned by the existing [builder lock](../tools/current_runtime/portable_training_f32_3395_cold_v1/builder-lock.json). The existing stack-budget toolchain workflow supplies these tools; arbitrary binaries are refused by their complete identities.

For source production alone:

```sh
make unified3395-source UNIFIED3395_SOURCE_OUTPUT=build/joint3395-source-only
```

To build from an already completed, unchanged source output:

```sh
python3 -I -S -B tools/current_runtime/portable_training_f32_3395_cold_v1/build.py \
  --source-work build/joint3395-source-only \
  --compiler /absolute/path/to/stack-module-compiler \
  --linker /absolute/path/to/stack-linker-session \
  --output build/joint3395-native-from-existing-source
```

## What the entry verifies

The source producer verifies all 825 complete input identities and every original source gate, including the original whole-source inverses, SSA, call arities and call graph checks. The native entry rereads the actual source reports and all four source processes' complete terminal and stream files. It builds both native images afresh and compares all 94 products and modes, then reads them again after both builds. It retains the original 16 MiB image, 64-object, 8192-instruction and 256-function unit limits.

The expected native image is 12,525,568 bytes, SHA-256 `7addbce8a9aab618099a6296349b13db87f8b352fec634f57cddbac648b90d52`, with 29 units. Each source/native output directory contains a top-level report; native output also contains the full paired controller report under build/report.json, complete process records and both sets of native products.

## Executed evidence and remaining qualification

The [complete source archive and actual execution observation](../reports/portable_training_f32_3395_primary_v1/README.md) preserve the source execution and paired native outcome. The independent H execution preserves the original complete native image evidence. A later Primary environment failure interrupted export of that additional Primary native report archive; the source archive had already reached Git. The [recovered entry check](../tools/current_runtime/portable_training_f32_3395_cold_v1/evidence/package-recovery-v1/README.md) binds the published executable code to the original observed identities and records an actual H source check.

The original 16-case F32 execution on this image retains four tanh-backward rounding failures and all 24 differing fields. [Exact integer analysis](../tools/reviews/f32_tanh_backward_rounding_v1/README.md) identifies the split-versus-fused derivative rounding responsible for those words. The corrected image requires its own original numerical and shared-image regression executions. These build targets do not grant full PyTorch acceptance; [the full acceptance ledger](../compatibility/full-acceptance.json) remains authoritative.
