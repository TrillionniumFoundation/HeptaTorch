# Tracked leaf gradient seeds (R41, v21)

This HIA increment admits valid tracked leaf tensors as explicit gradient seeds. It changes three conditions in `r41_rankn_external_seed_valid` so the leaf `requires_grad` flag may be either 0 or 1. Descriptor, dtype, shape, layout, public-reference, Version, zero-operation and zero-parent-graph requirements remain enforced.

The fixed original six-case population moves from **2 passed / 4 failed** on v19 to **6 passed / 0 failed** on the new native image. All six native lifetime checks and complete saved-wire replays pass. The original observer, case plan and frozen Torch reference remain unchanged. Both baseline and successful observations are retained in [CHECKPOINT.json](CHECKPOINT.json).

## Apply the complete source change

First produce the complete v20 capacity source using [the capacity package](../rankn_capacity_r41_v1/README.md), then run:

```sh
python3 -I -S -B tools/current_runtime/rankn_tracked_seed_r41_v1/apply.py \
  --basis /absolute/repo/build/source-v20-capacity \
  --output /absolute/repo/build/source-v21-tracked-seed

python3 -I -S -B tools/current_runtime/rankn_tracked_seed_r41_v1/apply.py \
  --basis /absolute/repo/build/source-v21-tracked-seed \
  --output /absolute/repo/build/reversed-v21-tracked-seed --reverse
```

Outputs must be absent. The actual forward and reverse applications compare all 46 source/tool files byte for byte. The six indexed payloads plus `INPUTS.json` freeze the full source contract, changed complete function, both manifests and complete before/after unit layout.

## Native result and scope

All 42 units were compiled afresh and the linker ran once. The resulting 15,028,224-byte image is `37354bc1e987780547c92b1375e9992e3415e3c4875da399c507b8ca5ae54f6a`. The runtime is `d74a132cf765ece24a26d8c38997ebd29210e2b19d43d4cd9a96ef5c66bafd51`; the manifest is `90967427942c6dd20b6b54e8a077883b61467b9f24d0bf7c3dcbee9427068bdf`.

The implementation retains 3,964 functions and every other complete function body. It adds three instructions and no calls, leaving 700 of the original 32,768 external-call slots available. All fourteen original compiler/linker limits remain fixed. The paired thirteen-module frontend is unchanged, as are the existing stride-sensitive reduction, self-multiply and SavedVariable-version implementations.

This checkpoint publishes the source, complete source inverse, cold-product verification and six-case tracked-seed result. The cumulative public entry and its complete same-image numerical populations are being integrated separately. The original seventeen full PyTorch acceptance gates retain their requirements and status HOLD.
