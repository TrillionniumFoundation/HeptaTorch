# HIA transpose_copy.int on the complete 2019 parent

The complete candidate is [aggregate.hepta](aggregate.hepta): 2026 HIA functions, 6,350,899 bytes, SHA256 `1c397db2248bdaa0ad0520dd4081dae5dd6e687f53581610553e4eac01aaab11`.

## Implemented domain

Wire 168 accepts rank 5–64 F32, Bool, I64, F64, Half and BF16 tensors with gradients disabled. It normalizes the two axes, computes the transposed shape and copies logical elements into independent dense storage. The source may be a strided, overlapping or zero-stride view. Equal-axis requests still produce independent storage; empty tensors preserve transposed metadata.

The six operation bodies use the current descriptor and ownership routines. Their copy-helper calls bind to `u1524_rankn_copy_within_owner`; its full body is identical to the original helper except for the definition name. The old dispatcher is retained as `rankn_transpose_copy_previous_command`; 2018 other parent functions remain byte-identical. A duplicate SSA name in the original uncompiled 1572 command was corrected together with its only use. Complete inverse bodies and both failed authoring drafts are retained in [lineage](lineage/).

## Actual execution

[The actual evidence](../../../evidence/transpose-copy168-common2026-local-v1/README.md) records a fresh 37-object build and one link, producing a 7,798,784-byte Linux x86-64 executable, SHA256 `abaabf86be6061751f13a272c70f776a8a655f01046201df89bc52ee5f5082e9`. No application object was reused.

The [frozen native qualification](../../../tests/transpose_copy168_common2019_v1/qualify.py) passed 72 fixed cases in both release orders: 144 complete lifetimes. It checked integer-coordinate results, independent mutation in both directions, complete ownership tables, real stale handles and rollback after a successful copy followed by a malformed trailing frame. All 864 committed tensors were released. Sixteen finite protocol controls, including two actual requires-grad fixtures, passed.

Independent PyTorch comparison, allocator-capacity fault injection, private-dtype/rank-65 operator fixtures and automatic AD remain open. These finite results do not complete the full operator contract. The default 800-function application and complete-contract counters are unchanged.

## Rebuild

Use the fixed compiler/linker identities from the evidence and fresh output directories. These are the unchanged repository build entry points used by the actual run:

```sh
python -I -S -B tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py \
  --runtime tools/current_runtime/transpose_copy168_common2019_v1/aggregate.hepta \
  --rng tools/current_runtime/integrated_is_set_to1317_v1/rng03.hepta \
  --owners tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta \
  --name transpose2026_v1 --prefix transpose2026_v1 \
  --output /absolute/new/partition

python -I -S -B tools/current_runtime/linker_input32_v1/portable.py \
  --manifest /absolute/new/partition/manifest.json \
  --source-root /absolute/new/partition \
  --compiler /absolute/fixed/stack-module-compiler \
  --linker /absolute/fixed/generator-session-linker32 \
  --output /absolute/new/native

python -I -S -B tests/transpose_copy168_common2019_v1/qualify.py \
  --build /absolute/new/native --binary /absolute/new/native/heptatorch \
  --output /absolute/new/qualification
```

[compose.py](compose.py) reconstructs the source from the fixed 2019 parent and original 1572 source using `--parent`, `--original1572` and a new `--output`. It verifies complete source identities, function bodies, dependency bindings and inverse reconstruction. Python orchestrates builds and tests; the tensor implementation is HIA.
