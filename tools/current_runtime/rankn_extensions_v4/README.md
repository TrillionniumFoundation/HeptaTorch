# Cumulative differentiable clone and chained-layout runtime

This builder produces the complete fixed 2,506-function HIA runtime from the
chain2414 base. Its nine stages compose rounding, mixed-dtype joins, the legacy
F64 repair, read-only validation, argmin/argmax, typed copying, logical
reductions, chained-layout autograd and differentiable F32 clone.

The final stage reconstructs both original derivation chains: the frozen clone
module on 2455 and the logical/layout modules ending at 2484. All mathematical
kernels retain their original bytes. Six clone wrappers retain the current
layout parent's complete bodies through explicit aliases, and the inverse
recovers every byte of the complete 2484 parent.

## Build the fixed composition

```sh
python3.12 -I -S -B tools/runtime_cli/build.py \
  --profile extensions2506 \
  --parent /build/chain2414/composed/aggregate.hepta \
  --compiler /tools/stack-module-compiler \
  --linker-image16 /tools/generator-session-linker-image16 \
  --output /new/extensions2506
```

Omit `--parent` and supply the pinned input32 `--linker` to reconstruct the
complete historical chain2414 ancestry using its original paired cold build.
For source construction, select `--source-only`, supply the exact parent, and
omit native tools. Every route uses a fresh output directory.

The parent source SHA-256 is
`140cd0bc26e87a1a740aa3d4707cfd4c018ecd0a90ed821a2114cbedf7307dc7`.
The final source SHA-256 is
`e7add973f53e3cf93e7b51efba174c60a0bed41a6d2a50c48e24c9df27e39a14`.
The 45-unit native image SHA-256 is
`cbb95a8f4bf109bcaf8c361e8f4c206730ef0847500a2df29bc4f7e78f1a44d1`.

Every source stage and its complete admission record is retained. The launcher
checks all nine physical stage identities and every bound producer input,
followed by the complete final source and executable. The builder derivation
restores the entire v3 builder byte for byte.

[native-cli-readback-v1.json](native-cli-readback-v1.json) records an actual
successful execution of this complete CLI route: nine compositions, 45 fresh
native units, 93 unchanged bound inputs and final physical source/ELF readback.
The 18 launcher checks include the real argument surfaces of all nine builders.

## Native execution evidence

[The clone and cross-entry tests](../../../tests/rankn_clone_composed_v1/README.md)
record 1,040 backwards in the full original clone gate, both actual OOM refusals
with identical-request recovery, and 22 cross-entry scenarios on this exact
image. Cross-entry cases cover accepted 60021 views, refused noncontiguous
intermediate chains, and refusal of a clone as a 60021 view base. The original
clone numerical, ownership, resource and lifetime predicates remain unchanged.

Native compilation and execution qualification have separate records. The
function census identifies this composition; it is not an upstream API coverage
percentage. Whole-image regressions must execute against this exact final
source and ELF.
