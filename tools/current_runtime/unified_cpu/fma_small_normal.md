# Common-image FMA small-normal projection

Status: **SOURCE_RECONSTRUCTED_NOT_EXECUTED**.

This opt-in source projector applies the original PR120 guard change to an explicitly bound common CPU image. It does not change a default manifest or an old qualifier. The four original PR120 files are preserved byte for byte from commit `029d5f3cd4be69155a407323859da77c842dac76`.

`extend_fma_small_normal.project(parent, parent_sha256)` returns aggregate bytes and a source-only report. The complete parent SHA-256 is mandatory. The original PR120 projector and all four original FMA function bodies must match their pins before any replacement.

The only native instruction change is the lower magnitude immediate in conv_fma_gate_words:

| Guard | Before | After |
| --- | --- | --- |
| Lowest accepted nonzero absolute F32 word | 0x33800000 (2^-24) | 0x2f800000 (2^-32) |
| Largest accepted absolute F32 word | 0x41000000 (8) | unchanged |
| Positive and negative zero | accepted | unchanged |
| Nonfinite values | refused | unchanged |

The four FMA bodies are byte identical to the original PR115 implementation before projection. After projection, only conv_fma_gate_words may differ. Its new complete function SHA-256 must equal `8176073858ba362fd26eeb7aa1313f3fffbf78e474209c763bbc644d0a31df79`, and the complete inverse must restore the parent bytes exactly.

The parent must already contain signbit 126 and both bias-first 133 selectors. Entry, command, both FMA modes, the no-AD guard, automatic-route refusals, input ownership, and every other body remain unchanged. Retained source bytes are not runtime qualification.

## Bounded arithmetic reasoning

The fixed geometry has 18 products per output. An admitted nonzero binary32 operand has magnitude between 2^-32 and 8, so it is a multiple of 2^-55. Exact products are multiples of 2^-110; adding an admitted bias and rounding intermediate binary32 values preserves that lattice. Nonzero intermediate magnitudes cannot fall below 2^-110, which is above the binary32 normal threshold. Monotonic rounding with operand magnitude bounds limits each partial accumulator by 8+64k and the final absolute bound by 1160.

This explains the finite normal domain restriction. It does not prove a general Torch execution order or qualify arbitrary Conv2d shapes, dtypes, gradients, or hardware dispatch.

## Required execution evidence

The intended native qualification replays every original PR120 case and assertion: 90 old cases/1800 words, 76 expanded cases/1520 words, the positive and negative 0x2f7fffff neighbors, remaining domain refusals, automatic-route refusal, no-AD refusal, mode 2 refusal, and old explicit commands. The candidate and its immediate common-image parent must be compared under the actual locked Torch oracle. Only the explicit 126-to-133 packet mapping and bound source/ELF/install identities may differ.

The frozen PR117 FMA matrix expects its old domain-1 value, raw bytes ffff7f33, to be refused. The expanded image admits that value. Its original frozen gate must therefore be run unchanged and the failure retained. A separately named successor must replace only that one domain control per batch with a real exact-bit Torch comparison, require the immediate parent still to refuse it, and leave every other old numerical, ownership, AD, and mode assertion intact. A skipped assertion or a relabeled frozen PASS is not acceptable.

Each mode needs its actual oneDNN verbose implementation. An ATen AVX2 setting or CPU instruction flag does not prove the oneDNN/MKL path. Any MKL_CBWR=COMPATIBLE run is a separately recorded reference environment; an original default-environment failure remains evidence.

## Command line

```text
python3 -I -S -B tools/current_runtime/unified_cpu/extend_fma_small_normal.py \
  --parent-source build/common/aggregate.hepta \
  --parent-sha256 PARENT_SHA256 \
  --output build/common-fma-small
```

The output directory must be new. The source artifact and projection receipt confer no native-build, whole 35, or full PyTorch qualification. No execution result is claimed by this initial reconstruction commit.
