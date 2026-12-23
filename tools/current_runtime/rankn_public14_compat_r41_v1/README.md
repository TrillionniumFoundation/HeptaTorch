# Frozen layout and shared-graph checks with the public client

This package runs the unchanged sixteen-layout and twenty-shared-graph observations with a pinned fourteen-module public client. The original controllers require the historical thirteen-module client. The qualifier first preserves both original admission failures, then changes exactly one module-count line in a separate copy of each controller and updates that copy's own resource pin. Complete byte inverses recover both original controllers and resource indexes. Observers, references, numerical/lifetime assertions and wire replay remain unchanged.

The historical `qualify.py` binds the earlier public-client candidate. The current entry at [current_a996/qualify.py](current_a996/qualify.py) binds the exact client published at `a996a71691e96054673cde86f39b6114ffe58562`. Both have actually passed all 36 comparisons on V30 image `374b538aa4835839943a6599375f07a4d7a00c739e87e84562cb60efa197ee93`, with 36 complete lifetime checks and 36 full protocol replays.

Use absolute paths and a fresh output directory:

```sh
python3 -I -S -B tools/current_runtime/rankn_public14_compat_r41_v1/current_a996/qualify.py \
  --repository "$HT_REPO" \
  --client "$HT_CLIENT_CHECKOUT/bindings/python" \
  --native "$HT_V30_NATIVE" \
  --expected-image-sha256 374b538aa4835839943a6599375f07a4d7a00c739e87e84562cb60efa197ee93 \
  --output "$HT_PUBLIC14_FROZEN_RESULTS"
```

The repository must contain the pinned original layout16/graph20 packages and process supervisor. The native directory must contain the matching executable, aggregate source, manifest and complete 43-compiler/one-link build report. The qualifier checks these complete inputs, independently supervises child processes and verifies input bytes and physical identity after all phases.

[Archived reports and raw records](../../../artifacts/current_runtime/rankn_public14_compat_r41_v1/v30-frozen-populations) retain the original 62 paired-client cases as well as both public-client executions. Repeating the 36 frozen cases with a second client verifies client integration; it does not create 36 additional independent semantic cases.

The [V30 source package](../rankn_pair_semantics_joint_r43_v1/README.md) documents the native changes, other same-image populations and remaining admission work.
