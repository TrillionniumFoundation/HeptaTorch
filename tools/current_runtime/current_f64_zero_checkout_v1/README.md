# Build current3146 from a checkout

This entry reconstructs every required parent HIA source using the complete base and lossless transport already saved in Git. It then executes the unchanged original3131, original3143 and current3146 producers with their full source checks. No remote host, old temporary directory, historical executable or network download is used to recover runtime source.

From the repository root, supply the pinned native compiler and Image16 linker:

```sh
python3 -I -S -B tools/current_runtime/current_f64_zero_checkout_v1/build.py \
  --compiler /absolute/path/stack-module-compiler \
  --linker-image16 /absolute/path/stack-linker-session \
  --output /tmp/heptatorch-current3146-checkout
```

The two native tools remain explicit dependencies. Their full byte identities are checked before execution. `--source-only` reconstructs and fully checks the source without requiring those tools. Choose a fresh output directory outside the checkout; input files are never rewritten.

The recovered base, all five transported ancestors, all 247 complete literal bodies, all 38 original transport producers and the complete fixed checkout are checked before execution. Both original source composers run again, followed by the complete existing paired cold builder. Every compiler/linker check, all 184 paired-product comparisons, full original process cleanup and the original resource limits remain active. The current candidate contains 3,146 HIA functions and has source SHA-256 `f0b408a350fcf899dcc474a2efed52e7d9ea14a8da0a68d79b59b05d2ecb7824`.

This entry establishes reproducible source/build inputs. The candidate's numerical and whole-PyTorch qualifications remain separate and must execute on the resulting image.
