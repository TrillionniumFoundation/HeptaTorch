# Native Bool bitwise_not on the combined clone runtime

This layer adds Bool `bitwise_not` to the complete common2777 HIA source.
The existing unary protocol is `157 / version 1 / action 4`; the source handle
occupies word 3 and all four trailing words remain reserved. The original command
still validates the version, action, reserved fields and Tensor handle before it
calls the native operation.

The new wrapper selects a Bool input only for action 4 and the original unary
same-input call. It calls the complete existing Bool `logical_not` allocation,
layout and fill implementation. Every other path calls the entire old I64 unary
function, retained under a declaration-only alias. All 2,776 other original HIA
bodies remain byte-identical. No opcode, descriptor field or storage format is added.

## Source admission

The exact common2777 parent has 9,122,328 bytes and SHA-256
`4e4ec3e55e981e5ebe972e44119785cee752f44d0981bcbb5a411a149f721f40`.
The new common2778 source has 9,123,451 bytes and SHA-256
`c29ae1b2d817800d2ee8c29bdff5ddc31b60af9ae04fdc9e7e81fcb51f9818fd`.

The actual source admission independently reran every complete predecessor
composition, checked all 65 physical inputs, preserved the complete parent
inverse and all 217 reachable unary HIA dependencies, and reran the complete
CFG, SSA, call ABI, acyclic-call, u64 routing and read-only checks. All fourteen
additional read-only closures from the clone union remain identical. Three
corrupted sources were actually rejected after rebinding their candidate hash:
a missing old I64 alias, a changed selected action, and a changed original
logical scalar body.

The builder restores the complete original image16 driver byte for byte. Its
compiler, linker, fresh-object, partition, stack ABI and process checks remain
intact. It requires the final parent plus the four original source inputs:

```bash
python3 -I -S -B tools/current_runtime/rankn_bool_bitwise_not_v1/build.py \
  --parent /path/to/common2777/aggregate.hepta \
  --parent2769 /path/to/common2769/aggregate.hepta \
  --parent2764 /path/to/common2764/aggregate.hepta \
  --parent2699 /path/to/common2699/aggregate.hepta \
  --parent2712 /path/to/common2712/aggregate.hepta \
  --compiler /path/to/stack-module-compiler \
  --linker-image16 /path/to/stack-linker-session \
  --output /fresh/common2778-build
```

## Actual discovery and retained old behavior

The complete 311 Bool recipes from the original logical-not input producer were
executed against Torch 2.15.0+cpu, git
`d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`, with AVX2 and one thread.
All 622 actual calls agreed on complete output bytes, dtype, shape, stride,
offset and Version, covering 3,766 compared elements. The inputs include all
256 raw Bool scalar bytes, vector tails, empty inputs, transpose, gapped layouts,
overlap, broadcast strides, singleton axes and rank 64. Both outputs survived
release of their input and used independent Storage.

The old2704 ELF actually refused six corresponding public calls with status 7.
All 19 native frames and 24 complete Owner observations were retained, including
whole-transaction rollback and complete release. The new production layer and
the old refusal images have separate identities.

These discovery processes used their explicit small 64 MiB output budget.
They leave every existing full native qualification budget unchanged. The
reference records bind the three loaded Torch members before and after; they
do not provide custody of the whole installed wheel. The complete raw discovery
records and producer snapshots are retained separately from this source package.

This publication establishes the exact source combination and those discovery
observations. The final common2778 cold build and its complete native/pure gates
must record their own actual image and results. No earlier image's numerical
qualification is transferred and the complete PyTorch contract remains open.
