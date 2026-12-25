# Exact-source I64 Tensor/Tensor power collector

This is an executable finite collector for the independent `operator-inputs-gc-i64-tensor-power-v1` profile. It fixes 37 ordinary recipes and runs each through Tensor.pow, the public pow function, and the ** operator: 111 calls on exact-source PyTorch and 111 calls on HIA. It does not add a workflow or claim any actual Python, Torch, HIA, or numerical result.

## Required original producers

The HIA input is the complete repaired source-identity-v1 profile (7b54f20e76698a9a0092af3519b3652462708050), input fc1a5417ad4107f08dd70e3e1ba98a19b2c77756. The full reader rechecks the power runtime 36fe59216779bb70e2650e021ea97acd44a3275f, all 14 client files, both 53-module cold builds, 108 stopped tools and 114 product instances. It retains all 57 pair comparisons.

The oracle must be the complete original canonical-source producer (d1f52c72c5a404ef34c099e92baa5442976f31d2) and input 553b72291cf39c8780f0a211284621ccec568b73, for commit 31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457. Admission reruns that producer's full stopped reader, including source/submodules, raw Git materialization, built wheel, installed members and import-file identities. The old wheel-members JSON remains a fixed provenance input of the original producer; it is not an alternative numerical oracle.

The original reader requires the real job `frozen-pytorch-cpu-canonical`, its actual run/attempt/HEAD/ref and workspace. The collector does not fabricate this environment. It cannot be moved to another job by changing a label.

## Executable interfaces

Run the preflight with CPython 3.12:

```text
python3.12 -I -S -B continuation/i64_tensor_power_v1/functional-v1/preflight.py
  --repository ROOT --input ROOT/continuation/i64_tensor_power_v1/functional-v1/functional-input.json
  --input-sha256 e3df0789bd91d9a0dcc2d4d548c6e2cb39ca3c396bc2d1beb74033a3fe96ae3e --output FRESH_EXTERNAL_JSON
```

The preflight reads all 123 fixed files (23576605 bytes) and compiles all 52 Python inputs before loading project code. This package has not executed that step.

```text
python3.12 -I -S -B continuation/i64_tensor_power_v1/functional-v1/run_functional.py
  --mode run --repository ROOT --input ROOT/continuation/i64_tensor_power_v1/functional-v1/functional-input.json
  --input-sha256 e3df0789bd91d9a0dcc2d4d548c6e2cb39ca3c396bc2d1beb74033a3fe96ae3e
  --oracle-root ORIGINAL_CANONICAL_ORACLE_ROOT --profile-root COMPLETE_POWER_PROFILE_ROOT
  --output RUNNER_TEMP/heptatorch-i64-power-values-RUN_ID-RUN_ATTEMPT
```

The output must be fresh, outside the repository and both producer trees. The independent stopped read uses the same arguments with `--mode read --read-output FRESH_EXTERNAL_JSON`. The read destination must be outside every original tree.

## Retained comparisons

Recipes include the 437 scalar-value grid, signed extrema, negative exponents, broadcasting through rank five, gapped and permuted views, zero strides, overlap, empty tensors, a shared handle and shared storage. The operation is only no-grad I64 Tensor/Tensor power. Scalar-overload rejection rules are not substituted.

Every result retains all signed values, dtype, shape, strides, storage offset, complete physical/logical bytes and version. Input versions and full owned regions must remain unchanged. All 37 cases retain the original eight-table Owner zero gate and geometry release check. The original transport request/response/journal and process identity/EOF/exit checks remain in the stopped reader.

The reference runs on the actual source-built installed interpreter, with a fresh declared cache environment. Its original pure construct/snapshot functions are retained byte-for-byte. Complete output records and current expected/actual failure observations are written before returning an error. A failing phase cannot acquire numerical qualification.

Only the final parent admits the finite 37/111 scope, after both complete producer reads before/after, child supervision, complete reference/native comparison and stopped readback. Full PyTorch qualification remains false.

## Integration and budget boundary

The canonical CPU workflow already has a 360-minute job cap and 354 minutes of explicit noncheckout step caps. Appending this collector or a serial HIA build would not be a valid bounded workflow.

This package intentionally contains no Actions workflow. The future integration must prove a feasible concurrent build/resource schedule or add an explicit portable exact-source oracle export/import with new physical identities. It must not reuse the original context-sensitive reader under a fabricated job.

Collector run/read caps are 5,400/3,600 seconds. The run's explicit nested caps total 4,800 seconds; the read's total 2,400. Per reference/native child remains 600 seconds, each original oracle read 1,200 and each original profile read 600. These are bounds, not measured durations or a success guarantee.

## Failure retention

Keep complete parent/reference/native FAILURE records and `native/current-operation-failure.json` first. Preserve all per-case JSON, per-operation before/actual records and native transport summary; large full reports and raw traces require complete artifact retention with exact indexes. A future emitter must apply one shared 2 MiB console budget. No emitter or artifact transfer is implemented here.

Source/profile and oracle READY records are fixed in the derivation. The independent hosted review verifies bytes and interfaces only. It does not execute CPython or calculate numerical expected answers.
