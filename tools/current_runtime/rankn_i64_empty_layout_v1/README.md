# Native HIA empty-result default-layout correction

This successor closes the six observed opcode-150 operation-domain differences
for the two huge-empty I64 fixtures whose generic byte strides reach `2^63`
or `2^64`. It retains the original opcode-147 constructor domain, including the
separate trailing-zero fixture that fixed PyTorch cannot construct. It does not
claim general PyTorch API completion.

## Implementation and preservation

The exact 1,394-function parent source is
`1721b78b0d367c385bd8bcc3a95921eb8b71622d8c3e34f128be10be6f8acb90`.
Only `rankn_i64_default_permuted_strides` changes: its entry tests whether the
already validated output has zero elements. Nonempty outputs execute all
original checked stride blocks without any instruction changes in those blocks.
Two new HIA functions handle only empty generic output metadata.

All other **1,393 complete parent function bodies remain byte-identical**,
including constructor 147, arithmetic 149, reductions 151 and the public
dispatcher. [compose.py](compose.py) reconstructs the complete parent and proves
the whole reverse transformation byte for byte. No prior source package changes.

The empty-only path represents `TensorIteratorBase::compatible_stride`'s byte
stride bit patterns with explicit modulo-`2^64` multiplication and signed
division by eight. It then applies `TensorImpl::set_sizes_and_strides`'s reverse
dimension traversal: a negative requested element stride becomes one at the
last dimension or the following final stride times `max(following_size, 1)`.
That repair still rejects a result outside nonnegative signed-64 range.

No data element is addressed on this path. Input descriptor validation, Storage
bounds, nonempty addressing, contiguous-stride overflow checks, allocation
limits, ownership and transaction rollback are unchanged.

The interpretation is pinned to PyTorch commit
`d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`, specifically
[`TensorIterator.cpp`](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/TensorIterator.cpp)
and
[`TensorImpl.h`](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/c10/core/TensorImpl.h).
The [primary excerpt](evidence/tensorimpl-primary-excerpt.json) records the
latter Git blob and inspected lines. Actual Torch outputs were captured
independently before this correction. The HIA harness does not import Torch,
interpret HIA or perform numeric callbacks.

## Actual results

| Verification | Observed result |
| --- | --- |
| Complete source inverse | PASS: 1,396 functions, one changed parent body, two additions |
| Cold compile and link | PASS: 27 new objects and 28 real tool processes |
| Original 1394 parent control | 93 frames; reproduces all six narrower-domain operations |
| Corrected huge-empty control | 111 frames; all 12 comparable successes match original Torch, three matched errors preserve the complete Owner |
| Focused independent replay | All 204 parent/successor frames and 336 complete Owner observations replayed |
| Successor ownership lifecycle | All 15 results have independent Storage/Version/geometry and all owners are reclaimed |
| Inherited default-layout suite | 2,559 pairs, 7,677 requested operations, 8,109 frames; actual OOM/recovery and transaction cases pass |
| Independent default-layout replay | All 8,109 frames, 7,527 successful arithmetic calls, 368 refused transactions, 172 physical matrix cases and 12 lifecycle cases pass |
| Inherited Tensor cases | All 1,656 original cases / 25,019 native frames pass on this exact image |
| Legacy coexistence | All three baseline/legacy/mixed sessions / 423 frames and their independent replay pass |
| Dimension-reduction allocation/recovery | 16 real allocation refusals, 64 recovery reductions and 26 frames pass; independent replay passes |
| Negative-last and adjacent-negative strides | Two additional actual fixed-Torch fixtures / six outputs / 32 native frames match |

The complete inherited opcode-151 numerical matrix subsequently finished on this
same 1396 image: all 1,334 fixtures, 108,368 requested reductions, 480 invalid-axis
selections, 11,052 frames and 43 actual native processes pass. Independent replay
validates all 11,052 frames, 107,888 successful reductions, 1,207 refused
transactions and 22 read-only transactions. Its complete original records are
in `evidence/dimension-supplement`; the original core archive remains byte-identical.
The core archive's earlier README retains its truthful publication-time pending
status; this supplement closes that specific pending gate.

The inherited adapter changes only the original controller's exact function-count
assertion and complete build admission. Every test body and actual Torch
reference stays unchanged. Its receipt records both controller identities and
the whole reverse transformation.

### Six corrected operations and one preserved constructor difference

Inputs have strides `[5, 1, 2, 3, 4]`, zero elements and scalar 3 as the other
operand. Each row covers `add`, `sub` and `mul`.

| Input shape | Old 1394 result | Fixed Torch and 1396 output strides |
| --- | --- | --- |
| `[0, 262144, 262144, 65536, 256]` | Status 2 | `[262144, 1, 262144, 68719476736, 4503599627370496]` |
| `[0, 262144, 262144, 131072, 256]` | Status 2 | `[0, 1, 262144, 68719476736, 9007199254740992]` |

`[262144, 262144, 262144, 262144, 0]` with zero strides remains accepted by the
documented zero-aware native constructor, while fixed Torch reports prefix
multiplication overflow during construction. That original discrepancy stays
explicit in both native reports and is excluded from the 12 matching operations.

## Rebuild

| Artifact | SHA-256 |
| --- | --- |
| Native compiler | `b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f` |
| Session linker | `761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e` |
| Complete 1396 source | `ace80b9cf3a390d0486a6092cbb149a6e8c9b946cca00eb163e13e2ccc08ddf8` |
| Complete 5,931,008-byte executable | `480b1967b8710dbe2d17f1a7ffb2b597be4b4b909a6a0fe1db022320066dce0b` |

From the repository root, using CPython 3.12 and new output directories:

```sh
empty_layout_output=/absolute/path/to/new-empty-layout-build
empty_layout_compiler=/absolute/path/to/stack-module-compiler
empty_layout_linker=/absolute/path/to/stack-linker-session
empty_layout_builder=tools/current_runtime/integrated_is_set_to1317_v1
empty_layout_layer=tools/current_runtime/rankn_i64_empty_layout_v1

python3.12 -I -S -B "$empty_layout_layer/compose.py" \
  --output "$empty_layout_output/composed"
python3.12 -I -S -B "$empty_layout_builder/partition_portable.py" \
  --runtime "$empty_layout_output/composed/aggregate.hepta" \
  --rng "$empty_layout_builder/rng03.hepta" \
  --owners "$empty_layout_builder/owners.hepta" \
  --name rankn-i64-empty1396-v1 --prefix rankn_i64_empty1396 \
  --output "$empty_layout_output/source"
python3.12 -I -S -B "$empty_layout_builder/build_portable.py" \
  --manifest "$empty_layout_output/source/manifest.json" \
  --source-root "$empty_layout_output/source" \
  --compiler "$empty_layout_compiler" --linker "$empty_layout_linker" \
  --output "$empty_layout_output/native"
```

`qualify.py` takes `--binary`, `--build-report`, `--reference` and a new
`--output` directory. `--parent-control` selects the exact frozen 1394 image.
`replay.py` consumes `--native`, `--reference` and an output JSON path and checks
every original frame and physical Owner. `inherited_default.py` runs the full
existing default-layout suite with its original CLI arguments.

Complete selected raw records, actual build inputs/outputs and independent
replays are preserved in the evidence archive. Whole-system qualification,
additional dtypes, autograd and device implementations remain separate work.
