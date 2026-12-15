# Typed SGD IEEE arithmetic on opcode229

This independent successor extends the numeric input domain of `../typed_sgd229_v1/` to all raw Half/BF16 words, including infinities and NaNs. It keeps that stage's nonempty geometry, ownership, gradient binding, family, learning-rate, finite typed-alpha, Version and transaction checks.

Source admission and a complete native cold build passed. Native runtime differential validation is pending in the observation published here. The declared input domain is not a claim that every possible input combination was tested.

## Native changes

Only two inherited functions change:

- `tsgd229_value` implements IEEE arithmetic for the existing vector-prefix and scalar-tail paths.
- `tsgd229_finite` retains the complete read-before-write pass but checks readable raw16 words instead of finite numeric values.

The previous value function remains in a private alias, and two native helpers are appended. Every other2196 inherited function stays byte-identical. Removing the three additions, restoring the alias and reversing the two preflight calls reconstructs every byte of the exact parent source.

The wire remains `(229, 1, 1, parameter_token, lr_f32_bits, 0, 0, 0)`. The command router and response emitter do not change. No opcode228 alias is added.

## Arithmetic

The finite parent pins the complete upstream SGD, ufunc, CPU loop and Half/BF16 source files at PyTorch commit `d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`; see its `upstream-source-lock.json`.

For the fixed CPU AVX2, one-thread reference configuration, each complete32-element prefix uses F32 fused multiply-add followed by one typed rounding. Its NaN preference is gradient, alpha, parameter. The scalar tail rounds the product to the parameter dtype before the addition; its addition prefers a parameter NaN over a product NaN.

Half NaN signs and quiet payloads are preserved. BFloat16 narrowing uses raw word0xffff on the vector path and0x7fc0 on the scalar tail. Generated invalid operations produce the negative F32 indefinite word before typed conversion. The learning rate and its target-dtype alpha remain finite; this extension broadens parameter and gradient values only.

All tensor results are calculated by native HIA. The Python files author and validate source text.

## Fixed identities

| Item | Identity |
| --- | --- |
| Complete parent | 6,850,721 bytes,2198 functions; SHA-256 `9dc36c233e1b10a5775e94b2226223469756e2159bf48687c36954d5c96289da` |
| Composed source | 6,853,565 bytes,2201 functions; SHA-256 `0218f6e081281abd2a3c8401e12d775fa2d84140395a68192ba128658af3a901` |
| Authored HIA | 2,821 bytes; SHA-256 `a67e7e95249ec72e209bb408ff5b4edde73f2404d072cb77a1cce63578a6a8fa` |
| Observed native ELF | 8,368,128 bytes; SHA-256 `571eac0044400bb16b5e7d8856f0afdca28255e3bac2471c411cda33704bcda3` |

The cold build used40 units and41 native processes, with no object reuse and all recorded inputs unchanged. The image remains20,480 bytes below the existing8MiB linker limit. `local-cold-build.json` records compilation only.

## Build and validation

First compose and build the finite opcode229 parent. Then use a fresh output directory:

```sh
python3 -I -S -B tools/current_runtime/typed_sgd_ieee_v1/compose.py \
  --parent "$SGD_BUILD/native/runtime.hepta" --output "$IEEE_BUILD/composed"

python3 -I -S -B tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py \
  --runtime "$IEEE_BUILD/composed/aggregate.hepta" \
  --rng tools/current_runtime/integrated_is_set_to1317_v1/rng03.hepta \
  --owners tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta \
  --name typed-sgd-ieee2201 --prefix hiatyped_sgd --output "$IEEE_BUILD/source"

python3 -I -S -B tools/current_runtime/linker_input32_v1/portable.py \
  --manifest "$IEEE_BUILD/source/manifest.json" --source-root "$IEEE_BUILD/source" \
  --compiler "$HIA_COMPILER" --linker "$HIA_LINKER" --output "$IEEE_BUILD/native"
```

The separately maintained `tests/typed_sgd_v1` runner supplies the actual Torch reference and unchanged whole-Owner assertions. Its nonempty population contains76 finite cases and40 nonfinite cases. A result for those116 cases must be labelled as that subset. The four empty-tensor cases, optimizer objects, momentum, dampening, weight decay, maximize, foreach/fused variants and parameter groups remain outside this stage.
