# Combined HIA transpose and typed automatic backward

The complete source is [aggregate.hepta](aggregate.hepta): **2044 HIA functions**, 6,410,456 bytes, SHA256 `2280f308744eca43f5901f0143dbdd088b1c30b016bd49705a7fbdb2c5a1cf08`.

It combines the [2026 transpose implementation](../transpose_copy168_common2019_v1/README.md) and the [2037 typed automatic-backward implementation](../typed_autograd217_v1/README-wire217.md). All six transpose kernels and all 2036 non-dispatch functions of the autograd parent are byte-identical. The command chain handles wire168, then wire217, then the complete original2019 dispatcher. [whole-inverse.json](whole-inverse.json) records complete before/after bodies; [compose.py](compose.py) reconstructs both complete parent byte streams and verifies the same nine original RNG external bindings.

## Implemented behavior

- Wire168 creates an independent dense transpose copy for no-gradient rank5–64 F32, Bool, I64, F64, Half and BF16 tensors. Finite tests cover contiguous, strided, overlapping, zero-stride and empty sources, signed/equal axes and both release orders.
- Wire217 follows an existing enabled op44 view edge to a strict continuous Half/BF16 rank5–64 leaf, discovers that leaf automatically, computes the unchanged216 VJP and accumulates into its persistent gradient Tensor. Repeated backward updates the same gradient and its Version. Public gradient acquisition and clear use the original reference-counting and handle-rotation rules.
- Clearing a leaf's private gradient binding preserves existing public gradient handles. A later backward creates a new private gradient. Final graph/view/gradient release uses the original collection path.

The exact eight-word wire217 commands and existing constructor/leaf/view mappings are documented in the parent [wire contract](../typed_autograd217_v1/README-wire217.md). This finite traversal does not implement arbitrary DAG scheduling, nested/nonleaf automatic backward, higher-order differentiation or full PyTorch backward compatibility.

## Actual execution on this combined image

[Complete evidence](../../../evidence/combined2044-native-v1/README.md) binds this source to 37 freshly compiled objects and one link. The executable is 7,860,224 bytes, SHA256 `1b57d050cdac42c4269357bafed662062467c5c4c474b88e5dbfc7634c635824`.

Both suites were executed again against this exact new executable:

| Suite | Actual result |
| --- | --- |
| Transpose | 72 cases in two release orders; all144 lifetimes and16 protocol refusals passed; 9936 complete17-field snapshots,4922 frames,12585 Owner observations;864 committed tensors created and released |
| Typed automatic backward | Half/BF16 in two release orders; all4 native children passed;118 frames,384 Owner observations,106 full-role snapshots;shared-leaf accumulation,public references,clear/recreate,stale handles,shape refusal,late rollback and final reclamation checked |

Each suite kept its original semantic, ownership and failure conditions. Only complete source/build identity constants and cohort labels changed, with complete inverses. The combined-image results are new executions; no earlier PASS was transferred.

Independent official Torch comparisons are being connected to CI. No local Torch run is claimed here. Allocator-capacity faults, private dtype/rank65 transpose fixtures, arbitrary DAG AD and complete operator/system qualification remain open.

## Reconstruct and build

From the repository root, run the composer into a new directory:

```sh
python -I -S -B tools/current_runtime/combined_transpose_autograd2044_v1/compose.py --base tools/current_runtime/typed_autograd217_v1/parent2019.hepta --autograd tools/current_runtime/typed_autograd217_v1/candidate217.hepta --transpose tools/current_runtime/transpose_copy168_common2019_v1/aggregate.hepta --output /absolute/new/source
```

The committed aggregate is the exact resulting source. Use the existing `integrated_is_set_to1317_v1/partition_portable.py` with this aggregate, the fixed `rng03.hepta` and `owners.hepta`, and `--name combined2044_v1 --prefix combined2044_v1`. Build the resulting manifest with `linker_input32_v1/portable.py` and the fixed compiler/linker identities in the evidence. The actual controller, all fixed inputs and complete process records are in the archive. The default800 application is not changed by this separate candidate.
