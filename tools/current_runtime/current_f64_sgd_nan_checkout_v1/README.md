# Reproduce current3147 entirely from a Git checkout

Run the complete source reconstruction and paired native build with the fixed native HIA compiler and image16 linker:

```sh
python3 -I -S -B tools/current_runtime/current_f64_sgd_nan_checkout_v1/build.py \
  --compiler /absolute/path/stack-module-compiler \
  --linker-image16 /absolute/path/stack-linker-session \
  --output /tmp/heptatorch-current3147-checkout
```

`--source-only` reconstructs and validates the complete current3147 HIA source without invoking either native tool. The output directory must be fresh and outside the checkout. No preexisting runtime source, remote host, ambient cache or network access is used. Both exact tool identities remain explicit requirements for native mode.

The original complete current3146 checkout entry is retained and recovered exactly by counted whole-file inverses before execution. The source recovery implementation remains byte-identical. All original resource and process guards remain intact. After the original3131 and3143 stages, an explicit current3146 source stage supplies the eighth complete parent to the current3147 producer. Native mode builds both complete applications, compares all184 products and checks the complete resulting ELF against the independent actual H build.

This build does not execute application numerics or claim full PyTorch replacement. The original complete56 SGD/Saved tests and other runtime suites must run separately.
