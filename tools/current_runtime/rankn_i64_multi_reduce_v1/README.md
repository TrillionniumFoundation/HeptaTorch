# Native HIA I64 dimension-list reductions

Opcode **152** implements `sum`, `amin` and `amax` across a signed dimension
list for CPU, no-gradient I64 Tensors of rank 0–64. Negative dimensions, duplicate
rejection, empty-list/all-axis semantics, both keepdim forms, scalars, empty
axes and noncontiguous input addressing are covered by the exact
[protocol](PROTOCOL.md).

The complete **1,407-function HIA runtime** has passed a cold native build and
qualification against actual, separately captured PyTorch `2.15.0+cpu` at git
`d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`. The corpus contains **489 physical
inputs**, **47,694 valid-schema reduction selections** and **660 additional
invalid-axis requests**. It produced **45,342 exact successful outputs** and
**3,012 expected refusals**, including empty-selected-axis extrema. Independent
readback verifies every request/response frame and every recorded full physical
output. [Full qualification details](../../../tests/rankn_i64_multi_reduce/README.md)
include separate protocol/allocation controls and all original evidence.

## Exact parent preservation

The parent is the frozen 1,394-function opcode-151 source:

```text
1721b78b0d367c385bd8bcc3a95921eb8b71622d8c3e34f128be10be6f8acb90
```

Only the outer `command` function changes. All **1,393 other parent bodies**
remain byte-identical, and a complete renamed copy preserves the old dispatcher.
The 13 appended functions implement the new header, dimension mask, output
geometry, mapping, checked loads and reduction fill. No opcode 147–151 body or
old geometry restriction changes.

[compose.py](compose.py) reconstructs the exact parent through the existing
composition chain, verifies every replacement and addition, and removes the
entire appended tail to recover the complete parent byte for byte. Direct and
transitive source inputs are checked before and after composition. The
[source receipt](evidence/source-admission.json) retains the complete inverse
chain. It is a source proof; actual execution evidence is kept separately.

The native algorithm initializes fresh output storage, then scans the logical
input once. It uses normalized axes to map input coordinates to an output
position and checks both input and output physical addresses. Arithmetic is
modulo-2^64 for sum and signed I64 for extrema. Empty inputs perform no physical
loads. Existing constructors and release machinery own result data, Version
and high-rank geometry.

## Observed build and execution

| Check | Observed result |
| --- | --- |
| Complete 1407→1394 source inverse | PASS; 1,393 other parent bodies unchanged |
| Fresh compilation/link | PASS; 27 objects, 28 actual clean processes |
| Fixed Torch reference | 489 physical inputs, 47,694 reduction selections, 660 invalid-axis requests |
| Full native numeric/layout/lifecycle gate | PASS; 45,342 outputs, 3,012 refusals, 16,247 frames, 489 clean processes |
| Independent numeric/physical replay | PASS; every original frame and all 45,342 physical output snapshots |
| Protocol and allocation controls | PASS; 66 frames, 53 refused transactions, four late failures, two actual allocation refusals |
| Independent control replay | PASS; derives every first error and verifies complete Owner rollback |

The [cold receipt](evidence/cold-build.json) binds all actual compiler and
linker inputs/outputs and the native tools. This package claims one complete
cold build; any later integrated-runtime build and inherited regression results
are tracked by their own profile.

| Artifact | SHA-256 |
| --- | --- |
| Complete HIA source | `3982f4113f63d8cec14c528a7de49788885bb3a0fbf02824e02aa2034c6b405a` |
| Executed ELF | `46a4e2dd9aa962bce2e74dbf0c645f786108a37e57811b6cc101fe24af0d39e6` |
| Original fixed Torch observations | `1cb13213a885b6da0b81a79559c347f69f4f1451d8d009d7a2959e70eea07549` |

## Reproduce a complete build

Use CPython 3.12 and the pinned compiler/linker, with fresh output directories:

```sh
multi_output=/absolute/path/to/new-multi-reduction-build
multi_compiler=/absolute/path/to/stack-module-compiler
multi_linker=/absolute/path/to/stack-linker-session
multi_builder=tools/current_runtime/integrated_is_set_to1317_v1

python3.12 -I -S -B tools/current_runtime/rankn_i64_multi_reduce_v1/compose.py \
  --output "$multi_output/composed"

python3.12 -I -S -B "$multi_builder/partition_portable.py" \
  --runtime "$multi_output/composed/aggregate.hepta" \
  --rng "$multi_builder/rng03.hepta" --owners "$multi_builder/owners.hepta" \
  --name rankn-i64-multi1407-v1 --prefix rankn_i64_multi1407 \
  --output "$multi_output/source"

python3.12 -I -S -B "$multi_builder/build_portable.py" \
  --manifest "$multi_output/source/manifest.json" \
  --source-root "$multi_output/source" \
  --compiler "$multi_compiler" --linker "$multi_linker" \
  --output "$multi_output/native"
```

| Native tool | SHA-256 |
| --- | --- |
| `stack-module-compiler` | `b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f` |
| `stack-linker-session` | `761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e` |

This work closes a finite native dimension-list reduction gap. Floating/mixed
types, autograd, accelerator execution and full operator/system parity remain
outside this result; whole-PyTorch rewrite completion remains false.
