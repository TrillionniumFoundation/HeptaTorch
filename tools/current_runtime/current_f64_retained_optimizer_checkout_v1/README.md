# Self-contained retained F64 optimizer build

This entry reconstructs all source ancestors from the fixed Git recovery containers and invokes the complete current3150 paired builder. Supply only the original stack module compiler and Image16 linker; preexisting runtime aggregates are not required.

```sh
python3 -I -S -B tools/current_runtime/current_f64_retained_optimizer_checkout_v1/build.py \
  --compiler /absolute/path/to/stack-module-compiler \
  --linker-image16 /absolute/path/to/stack-linker-session \
  --output /new/empty/retained-optimizer-build
```

The `--source-only` option reconstructs and fully validates the same sources without native tools. Both modes preserve the original memory/disk reserves, process tree cleanup, timeouts and full-stream checks. Thirteen counted entry edits retain a complete inverse to the original3147 checkout entry. The original recovery implementation is byte-identical. The same exact original9-parent/current3150 source and all184 paired products are required. A completed native build must reproduce the independent H ELF `2c33bbec623237e92577044791b1cea9a32e67277a1156dd8e3d1bd5b8520676`.

Source reconstruction and native compilation do not qualify the new optimizer semantics. The independent96-case retained-parameter suite is tracked separately.
