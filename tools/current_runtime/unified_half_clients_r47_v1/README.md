# Unified half clients

This increment applies the historical half/BFloat16 literal construction and half/BFloat16/Float8 graph ownership routes to both complete published unified client sets. Existing integer gradient diagnostics remain unchanged. It also adds post-native error translation for low-rank half/BFloat16 backward shape mismatches, complex seeds and tensors without gradients.

The new diagnostic helper reads physical dtype metadata with opcode 96/action 6 before low-rank shape metadata with opcode 13. Only half outputs enter the new classification; seed dtype is unrestricted. A rejected physical read preserves the original backward rejection. Malformed protocol responses remain errors. Existing Float64 high-rank error handling remains byte-for-byte intact, including its pre-existing ordinary metadata query; this increment does not claim to remove that original path's rebasing behavior. High-rank seed inspection is outside this new helper's scope.

`COMPLETE_SOURCE_EDITS.json` contains both complete original and candidate Tensor files plus exact forward/inverse edits. The two candidate `_tensor.py` files are the actual source deliverables. The remaining 26 files are copied unchanged from the pinned unified input.

## Materialize the 28 files

```sh
python3 -I -S -B CHECKOUT/tools/current_runtime/unified_half_clients_r47_v1/MATERIALIZE.py \
  --repository CHECKOUT \
  --unified-clients UNIFIED_OUTPUT \
  --output FRESH_OUTPUT
```

The input and direct client output directories are `client14` and `canonical_client14`. The entry verifies the complete original 28 files, both full-file inverses, both frontend/backward edit orders, and Python syntax of all before/after files. Use absolute paths and a fresh output outside all inputs.

To bind the clients to the separately composed source82, add:

```sh
--source-assembly COMBINED_OUTPUT/candidate \
--source-index COMBINED_OUTPUT/STATIC_SOURCE_INDEX.json
```

This optional mode executes the fixed original 18797-byte builder's source gate with the original 64 units and all 14 limits. It copies source82 unchanged into `FRESH_OUTPUT/candidate/source82` and places the clients beside it under `client14` and `canonical-client14`. The external-call count is carried from the validated source index; function/block/instruction counts are independently checked. No compiler or native process runs in this entry.

## Verification state

Root and an independent reviewer read the complete changes and materializer, and independently verified exact full-file forward/inverse composition and both edit orders. Git full-body readback matches the published byte identities. Python execution, original-source execution, native behavior, graph lifetime and original test-suite regression remain pending in the unavailable execution environment. Original cases 2832, 2833 and 2838 identify the diagnostic failures being addressed; they have not been rerun against this candidate. No new passing native count or full SOURCE admission is claimed.

The channels-last cast path, BF16 in-place fill and half-to-complex native changes are separate ongoing increments. This package does not replace their missing implementation or validation.
