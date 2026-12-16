# Cumulative logical reductions and chained-layout autograd

This builder composes the complete fixed chain2414 runtime through eight
source stages: rounding, mixed-dtype joins, the legacy F64 repair, read-only
validation, argmin/argmax, typed copying, logical reductions, and chained-layout
autograd. The resulting HIA source contains 2,484 functions.

The logical interface uses opcode 60019. Chained-layout autograd uses 60021,
preserving the published argmin/argmax interface at 60017. Each stage checks its
complete parent inverse and binds the full source, source admission and producer
inputs. The layout stage also receives the original complete 2414 source so it
can reconstruct and invert the historical layout implementation.

## Build

The unified entry point selects all eight stages:

```sh
python3.12 -I -S -B tools/runtime_cli/build.py \
  --profile extensions2484 \
  --parent /build/chain2414/composed/aggregate.hepta \
  --compiler /tools/stack-module-compiler \
  --linker-image16 /tools/generator-session-linker-image16 \
  --output /new/extensions2484
```

Omit `--parent` and supply the pinned input32 `--linker` to reconstruct the
complete historical chain2414 ancestry with its original paired cold build.
For source construction alone, select `--source-only`, supply the exact parent,
and omit the native tools. Every route requires a fresh output directory.

The exact parent SHA-256 is
`140cd0bc26e87a1a740aa3d4707cfd4c018ecd0a90ed821a2114cbedf7307dc7`.
The complete final source SHA-256 is
`3930f8d2a08965187edef78577bb2fe2ca81b458db8a6a618ac321d006d1f1a6`.
The actual 44-unit native image SHA-256 is
`8cb576ed678d6d27c56667c3abfd5b8136c5797bbba566e02df5cc72108ea919`.

## Recorded validation

[native-cli-readback-v1.json](native-cli-readback-v1.json) records the actual
provided-parent native CLI build, all eight physical source-stage readbacks,
complete bound-input checks, fresh native compilation, and the independent
source-only construction. Both routes reproduce the fixed final source. The
builder's derivation record restores the previous complete v2 builder exactly.

The same exact ELF has separate execution evidence for all 1,692 chained-layout
cases and complete raw replay in
[the layout test package](../../../tests/rankn_layout_protocol_v2/README.md),
whose receipt also binds all 766 argmin/argmax cases on this ELF. Further
whole-image execution gates are recorded separately. Function counts identify
source compositions and do not measure upstream PyTorch API coverage.
